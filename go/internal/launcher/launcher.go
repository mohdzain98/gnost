// Package launcher finds the gnost program of one version, or downloads it, and starts it.
// It holds no analysis logic. All of its own messages go to standard error, so the output of
// gnost (JSON, the MCP protocol) stays as it is.
package launcher

import (
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

const (
	releases = "https://github.com/mohdzain98/gnost/releases/download"
	// probeEnv marks the question "which version are you?". A launcher that is asked does not answer:
	// `go install` puts it on the PATH under the name gnost, and it must not find itself for ever.
	probeEnv     = "GNOST_LAUNCHER_PROBE"
	alternatives = "Other ways to run GNOST: npx gnost-cli, uvx gnost, or Docker (https://gnost.readthedocs.io)."
)

// launcher is what one run needs to know; tests fill it with a fake release server and folders.
type launcher struct {
	version string // the release to run, such as 0.12.0; empty for a local build
	home    string // the cache folder, ~/.gnost
	path    string // the PATH to search
	goos    string
	goarch  string
	baseURL string
	client  *http.Client
	pause   time.Duration // before the second attempt of a download; the third waits twice as long
	stderr  io.Writer
	verbose bool
}

// Main starts gnost with these arguments and returns the exit code.
func Main(args []string) int {
	if os.Getenv(probeEnv) != "" {
		return 1
	}
	exe, err := locate()
	if err == nil {
		var code int
		if code, err = start(exe, args); err == nil {
			return code
		}
		err = fmt.Errorf("cannot start %s: %w\n%s", exe, err, alternatives)
	}
	fmt.Fprintln(os.Stderr, "gnost launcher:", err)
	return 1
}

// locate reads the environment and finds the program.
func locate() (string, error) {
	version, err := wantedVersion(buildVersion(), os.Getenv("GNOST_VERSION"))
	if err != nil {
		return "", err
	}
	home, err := cacheHome()
	if err != nil {
		return "", err
	}
	l := &launcher{
		version: version,
		home:    home,
		path:    os.Getenv("PATH"),
		goos:    runtime.GOOS,
		goarch:  runtime.GOARCH,
		baseURL: releases,
		client:  newClient(),
		pause:   2 * time.Second,
		stderr:  os.Stderr,
		verbose: os.Getenv("GNOST_VERBOSE") == "1",
	}
	return l.find()
}

// cacheHome is ~/.gnost, or the folder GNOST_HOME names, as in gnost itself.
func cacheHome() (string, error) {
	if home := os.Getenv("GNOST_HOME"); home != "" {
		return filepath.Abs(home)
	}
	home, err := os.UserHomeDir()
	if err != nil {
		return "", fmt.Errorf("cannot find the home folder (set GNOST_HOME): %w", err)
	}
	return filepath.Join(home, ".gnost"), nil
}

// find returns the program to start: one on the PATH of the right version, the cache, or a download.
func (l *launcher) find() (string, error) {
	for _, exe := range l.onPath() {
		found := versionOf(exe)
		if found != "" && (l.version == "" || found == l.version) {
			l.debugf("using %s (version %s, from the PATH)", exe, found)
			return exe, nil
		}
		l.debugf("skipping %s (version %q, wanted %q)", exe, found, l.version)
	}
	if l.version == "" {
		return "", fmt.Errorf("this is a local build without a release version, and there is no gnost on the PATH.\n" +
			"Set GNOST_VERSION (for example 0.12.0) to choose a release")
	}
	return l.cachedOrDownloaded()
}

func (l *launcher) logf(format string, args ...any) {
	fmt.Fprintf(l.stderr, "gnost launcher: "+strings.TrimSuffix(format, "\n")+"\n", args...)
}

func (l *launcher) debugf(format string, args ...any) {
	if l.verbose {
		l.logf(format, args...)
	}
}
