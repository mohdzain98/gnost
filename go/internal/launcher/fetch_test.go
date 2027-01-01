package launcher

import (
	"archive/tar"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"sync"
	"testing"
)

func read(t *testing.T, path string) string {
	t.Helper()
	text, err := os.ReadFile(path)
	must(t, err)
	return string(text)
}

// leftovers are the names in the version folder of the cache.
func leftovers(l *launcher) []string {
	var names []string
	entries, _ := os.ReadDir(filepath.Join(l.home, l.version))
	for _, e := range entries {
		names = append(names, e.Name())
	}
	return names
}

func TestTheProgramIsDownloadedOnceAndThenTakenFromTheCache(t *testing.T) {
	server := linuxRelease(t)
	l, _ := launcherFor(t, server)
	want := filepath.Join(l.home, "1.2.3", "linux-x64", "gnost", "gnost")
	for run := 1; run <= 2; run++ {
		exe, err := l.find()
		must(t, err)
		if exe != want || read(t, exe) != "the program" {
			t.Fatalf("run %d: got %s", run, exe)
		}
	}
	if got := server.requests(); !reflect.DeepEqual(got, []string{sumsFile, linuxArchive}) {
		t.Fatalf("asked for %v", got)
	}
	if got := leftovers(l); !reflect.DeepEqual(got, []string{"linux-x64"}) {
		t.Fatalf("left in the cache: %v", got)
	}
}

func TestTheWindowsArchiveIsAZip(t *testing.T) {
	server := newRelease(t, "gnost-1.2.3-win32-x64.zip", zipball(t,
		entry{name: "gnost/_internal/"}, entry{name: "gnost/gnost.exe", body: "the program"}))
	l, _ := launcherFor(t, server)
	l.goos = "windows"
	exe, err := l.find()
	must(t, err)
	if filepath.Base(exe) != "gnost.exe" || read(t, exe) != "the program" {
		t.Fatalf("got %s", exe)
	}
}

func TestAWrongChecksumInstallsNothing(t *testing.T) {
	server := linuxRelease(t)
	server.files[sumsFile] = []byte(strings.Repeat("0", 64) + "  " + linuxArchive + "\n")
	l, _ := launcherFor(t, server)
	_, err := l.find()
	if err == nil || !strings.Contains(err.Error(), "checksum") {
		t.Fatalf("got %v", err)
	}
	if got := leftovers(l); got != nil {
		t.Fatalf("left in the cache: %v", got)
	}
}

func TestAnArchiveWithoutAChecksumIsNotDownloaded(t *testing.T) {
	server := linuxRelease(t)
	server.files[sumsFile] = []byte("00ff  other.whl\n")
	l, _ := launcherFor(t, server)
	if _, err := l.find(); err == nil || !strings.Contains(err.Error(), "no checksum") {
		t.Fatalf("got %v", err)
	}
	if got := server.requests(); !reflect.DeepEqual(got, []string{sumsFile}) {
		t.Fatalf("asked for %v", got)
	}
}

func TestADamagedCopyIsReplaced(t *testing.T) {
	l, _ := launcherFor(t, linuxRelease(t))
	exe, err := l.find()
	must(t, err)
	must(t, os.WriteFile(exe, []byte("damaged"), 0o755))
	exe, err = l.find()
	must(t, err)
	if read(t, exe) != "the program" {
		t.Fatal("the damaged copy was used")
	}
}

func TestABrokenConnectionIsTriedAgain(t *testing.T) {
	server := linuxRelease(t)
	server.drop = 2
	l, log := launcherFor(t, server)
	_, err := l.find()
	must(t, err)
	if !strings.Contains(log.String(), "attempt 2 failed") {
		t.Fatalf("log: %s", log)
	}
}

func TestAMissingReleaseIsAskedForOnceAndNamesOtherChannels(t *testing.T) {
	server := linuxRelease(t)
	server.files = nil
	l, _ := launcherFor(t, server)
	_, err := l.find()
	if err == nil || !strings.Contains(err.Error(), "404") || !strings.Contains(err.Error(), "npx gnost-cli") {
		t.Fatalf("got %v", err)
	}
	if got := server.requests(); len(got) != 1 {
		t.Fatalf("asked for %v", got)
	}
}

func TestAnUnsupportedPlatformNamesOtherChannelsWithoutADownload(t *testing.T) {
	server := linuxRelease(t)
	l, _ := launcherFor(t, server)
	l.goarch = "arm64"
	_, err := l.find()
	if err == nil || !strings.Contains(err.Error(), "linux/arm64") || !strings.Contains(err.Error(), "uvx gnost") {
		t.Fatalf("got %v", err)
	}
	if got := server.requests(); got != nil {
		t.Fatalf("asked for %v", got)
	}
}

func TestLaunchersThatStartTogetherAllGetTheProgram(t *testing.T) {
	server := linuxRelease(t)
	// The race is rare (about one round in twenty before it was fixed), so each round starts from an empty cache.
	for round := 0; round < 100; round++ {
		first, _ := launcherFor(t, server)
		var wait sync.WaitGroup
		errs := make([]error, 5)
		for i := range errs {
			l := *first
			l.verbose, l.stderr = false, &strings.Builder{}
			wait.Add(1)
			go func(i int) {
				defer wait.Done()
				_, errs[i] = l.find()
			}(i)
		}
		wait.Wait()
		for _, err := range errs {
			must(t, err)
		}
		if got := leftovers(first); !reflect.DeepEqual(got, []string{"linux-x64"}) {
			t.Fatalf("round %d: left in the cache: %v", round, got)
		}
	}
}

func TestADownloadThatIsTooLargeIsRefused(t *testing.T) {
	server := linuxRelease(t)
	l, _ := launcherFor(t, server)
	file := filepath.Join(t.TempDir(), "file")
	if err := l.download(server.URL+"/v1.2.3/"+linuxArchive, file, 10); err == nil {
		t.Fatal("no error")
	}
}

func TestARedirectMayNotLeaveHTTPS(t *testing.T) {
	request := func(address string) *http.Request {
		parsed, err := url.Parse(address)
		must(t, err)
		return &http.Request{URL: parsed}
	}
	from := []*http.Request{request("https://github.com/a")}
	if err := checkRedirect(request("https://objects.example/a"), from); err != nil {
		t.Fatal(err)
	}
	if err := checkRedirect(request("http://objects.example/a"), from); err == nil {
		t.Fatal("http was followed")
	}
}

func TestNoEntryLeavesTheFolder(t *testing.T) {
	bad := map[string][]byte{
		"up.tar.gz":       tarball(t, entry{name: "../evil", body: "x"}),
		"absolute.tar.gz": tarball(t, entry{name: "/tmp/evil", body: "x"}),
		"link.tar.gz":     tarball(t, entry{name: "gnost/a", link: "../../evil", kind: tar.TypeSymlink}),
		"root.tar.gz":     tarball(t, entry{name: "gnost/a", link: "/etc", kind: tar.TypeSymlink}),
		"hard.tar.gz":     tarball(t, entry{name: "gnost/a", link: "../evil", kind: tar.TypeLink}),
		"device.tar.gz":   tarball(t, entry{name: "gnost/a", kind: tar.TypeFifo}),
		"through.tar.gz": tarball(t, entry{name: "gnost/a", link: "..", kind: tar.TypeSymlink},
			entry{name: "gnost/a/evil", body: "x"}),
		"up.zip":     zipball(t, entry{name: "../evil", body: "x"}),
		"damaged.gz": []byte("not an archive"),
	}
	for name, content := range bad {
		t.Run(name, func(t *testing.T) {
			folder := t.TempDir()
			archive := filepath.Join(folder, name)
			must(t, os.WriteFile(archive, content, 0o600))
			if err := unpack(archive, filepath.Join(folder, "out")); err == nil {
				t.Fatal("no error")
			}
			if _, err := os.Lstat(filepath.Join(folder, "evil")); err == nil {
				t.Fatal("a file was written outside the folder")
			}
		})
	}
}

func TestLinksInsideTheArchiveAreKept(t *testing.T) {
	folder := t.TempDir()
	archive := filepath.Join(folder, "a.tar.gz")
	must(t, os.WriteFile(archive, tarball(t,
		entry{name: "gnost/Python", link: "Versions/3.12/Python", kind: tar.TypeSymlink},
		entry{name: "gnost/Versions/3.12/Python", body: "python"},
		entry{name: "gnost/copy", link: "gnost/Versions/3.12/Python", kind: tar.TypeLink},
	), 0o600))
	if err := unpack(archive, filepath.Join(folder, "out")); err != nil {
		t.Skipf("this system makes no links: %v", err)
	}
	for _, name := range []string{"Python", "copy"} {
		if got := read(t, filepath.Join(folder, "out", "gnost", name)); got != "python" {
			t.Fatalf("%s holds %q", name, got)
		}
	}
}
