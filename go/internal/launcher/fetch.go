package launcher

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"
)

const (
	attempts    = 3
	sumsFile    = "SHA256SUMS"
	maxSums     = 1 << 20   // bytes
	maxArchive  = 500 << 20 // bytes; a release archive has 50 to 70 MB
	marker      = "installed.txt"
	dialTimeout = 30 * time.Second
	idleTimeout = 60 * time.Second // for the first byte of an answer
	fetchLimit  = 30 * time.Minute // for one attempt, on a slow line
)

// platforms are the release archives, by GOOS/GOARCH.
var platforms = map[string]string{
	"darwin/arm64":  "darwin-arm64",
	"linux/amd64":   "linux-x64",
	"windows/amd64": "win32-x64",
}

// statusError is an answer that is not the file. Asking again does not help.
type statusError struct{ status string }

func (e statusError) Error() string { return "the server answered " + e.status }

func newClient() *http.Client {
	transport := http.DefaultTransport.(*http.Transport).Clone() // keeps HTTPS_PROXY and NO_PROXY
	transport.DialContext = (&net.Dialer{Timeout: dialTimeout}).DialContext
	transport.ResponseHeaderTimeout = idleTimeout
	return &http.Client{Transport: transport, Timeout: fetchLimit, CheckRedirect: checkRedirect}
}

// checkRedirect follows GitHub to its download host, but never from https to http.
func checkRedirect(next *http.Request, before []*http.Request) error {
	if len(before) >= 10 {
		return errors.New("too many redirects")
	}
	if before[0].URL.Scheme == "https" && next.URL.Scheme != "https" {
		return fmt.Errorf("refusing a redirect to %s without https", next.URL.Host)
	}
	return nil
}

// cachedOrDownloaded returns the program of this version from the cache, and fills the cache first
// when it has no intact copy. The Maven plugin uses the same folders and the same marker file.
func (l *launcher) cachedOrDownloaded() (string, error) {
	key, ok := platforms[l.goos+"/"+l.goarch]
	if !ok {
		return "", fmt.Errorf("there is no gnost binary for %s/%s.\n%s", l.goos, l.goarch, alternatives)
	}
	dir := filepath.Join(l.home, l.version, key)
	exe := filepath.Join(dir, "gnost", programName(l.goos))
	if intact(dir, exe) {
		l.debugf("using %s (from the cache)", exe)
		return exe, nil
	}
	if err := l.install(key, dir); err != nil {
		return "", fmt.Errorf("cannot install gnost %s: %w\n%s", l.version, err, alternatives)
	}
	l.debugf("installed %s", exe)
	return exe, nil
}

// intact reports whether the program is there and is the one that was unpacked. The marker holds the
// checksums of the archive and of the program.
func intact(dir, exe string) bool {
	text, err := os.ReadFile(filepath.Join(dir, marker))
	if err != nil {
		return false
	}
	sums := strings.Fields(string(text))
	actual, err := sumOf(exe)
	return err == nil && len(sums) == 2 && sums[1] == actual
}

// install downloads, checks and unpacks a release archive. The work happens in a folder beside the
// target, and one rename puts it in place: a stopped run never leaves half a program behind.
func (l *launcher) install(key, dir string) error {
	parent := filepath.Dir(dir)
	if err := os.MkdirAll(parent, 0o755); err != nil {
		return err
	}
	work, err := os.MkdirTemp(parent, key+".part-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(work)

	name := fmt.Sprintf("gnost-%s-%s.tar.gz", l.version, key)
	if l.goos == "windows" {
		name = fmt.Sprintf("gnost-%s-%s.zip", l.version, key)
	}
	release := l.baseURL + "/v" + l.version + "/"
	sums := filepath.Join(work, sumsFile)
	if err := l.download(release+sumsFile, sums, maxSums); err != nil {
		return err
	}
	wanted, err := listedSum(sums, name)
	if err != nil {
		return err
	}
	l.logf("downloading %s%s (once, into %s)", release, name, dir)
	archive := filepath.Join(work, name)
	if err := l.download(release+name, archive, maxArchive); err != nil {
		return err
	}
	actual, err := sumOf(archive)
	if err != nil {
		return err
	}
	if actual != wanted {
		return fmt.Errorf("the checksum of %s is %s, not %s; the file was thrown away", name, actual, wanted)
	}
	unpacked := filepath.Join(work, "unpacked")
	if err := unpack(archive, unpacked); err != nil {
		return fmt.Errorf("cannot unpack %s: %w", name, err)
	}
	program, err := sumOf(filepath.Join(unpacked, "gnost", programName(l.goos)))
	if err != nil {
		return fmt.Errorf("%s holds no gnost program: %w", name, err)
	}
	if err := os.WriteFile(filepath.Join(unpacked, marker), []byte(wanted+" "+program+"\n"), 0o644); err != nil {
		return err
	}
	return l.place(unpacked, dir)
}

// placeAttempts and placePause bound how long place waits for a launcher that is working on the same folder.
const (
	placeAttempts = 20
	placePause    = 10 * time.Millisecond
)

// place moves the unpacked folder to its name, over a damaged copy if there is one. Another launcher
// may be doing the same at this moment: its removal of the folder can make ours fail, and its copy is as
// good as ours. So a failure is not an answer until the folder has been looked at again.
func (l *launcher) place(unpacked, dir string) error {
	exe := filepath.Join(dir, "gnost", programName(l.goos))
	var err error
	for attempt := 0; attempt < placeAttempts; attempt++ {
		if intact(dir, exe) {
			return nil
		}
		if err = os.RemoveAll(dir); err == nil {
			if err = os.Rename(unpacked, dir); err == nil {
				return nil
			}
		}
		time.Sleep(placePause)
	}
	if intact(dir, exe) {
		return nil
	}
	return err
}

// download saves a URL to a file. A lost connection is tried again, an answer like 404 is not.
func (l *launcher) download(url, file string, limit int64) error {
	var err error
	for attempt := 1; attempt <= attempts; attempt++ {
		if err = l.fetch(url, file, limit); err == nil {
			return nil
		}
		var status statusError
		if errors.As(err, &status) {
			break
		}
		if attempt < attempts {
			l.logf("attempt %d failed (%v), trying again", attempt, err)
			time.Sleep(time.Duration(attempt) * l.pause)
		}
	}
	return fmt.Errorf("cannot download %s: %w", url, err)
}

func (l *launcher) fetch(url, file string, limit int64) error {
	request, err := http.NewRequest(http.MethodGet, url, nil)
	if err != nil {
		return err
	}
	request.Header.Set("User-Agent", "gnost-go-launcher")
	response, err := l.client.Do(request)
	if err != nil {
		return err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		return statusError{response.Status}
	}
	out, err := os.Create(file)
	if err != nil {
		return err
	}
	size, err := io.Copy(out, io.LimitReader(response.Body, limit+1))
	if closed := out.Close(); err == nil {
		err = closed
	}
	if err == nil && size > limit {
		err = fmt.Errorf("the file is larger than %d bytes", limit)
	}
	return err
}

// listedSum reads the checksum of one file from the SHA256SUMS of the release.
func listedSum(sums, name string) (string, error) {
	text, err := os.ReadFile(sums)
	if err != nil {
		return "", err
	}
	for _, line := range strings.Split(string(text), "\n") {
		fields := strings.Fields(line)
		if len(fields) == 2 && strings.TrimPrefix(fields[1], "*") == name {
			return strings.ToLower(fields[0]), nil
		}
	}
	return "", fmt.Errorf("the release has no checksum for %s", name)
}

func sumOf(path string) (string, error) {
	file, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer file.Close()
	hash := sha256.New()
	if _, err := io.Copy(hash, file); err != nil {
		return "", err
	}
	return hex.EncodeToString(hash.Sum(nil)), nil
}
