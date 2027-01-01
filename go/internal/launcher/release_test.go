package launcher

import (
	"archive/tar"
	"archive/zip"
	"bytes"
	"compress/gzip"
	"crypto/sha256"
	"encoding/hex"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"testing"
)

// entry is one file, folder or link of an archive.
type entry struct {
	name, body, link string
	kind             byte // a tar type; 0 is a file
}

func tarball(t *testing.T, entries ...entry) []byte {
	t.Helper()
	var out bytes.Buffer
	zipped := gzip.NewWriter(&out)
	archive := tar.NewWriter(zipped)
	for _, e := range entries {
		kind := e.kind
		if kind == 0 {
			kind = tar.TypeReg
		}
		header := &tar.Header{Name: e.name, Typeflag: kind, Linkname: e.link, Mode: 0o755, Size: int64(len(e.body))}
		must(t, archive.WriteHeader(header))
		_, err := io.WriteString(archive, e.body)
		must(t, err)
	}
	must(t, archive.Close())
	must(t, zipped.Close())
	return out.Bytes()
}

func zipball(t *testing.T, entries ...entry) []byte {
	t.Helper()
	var out bytes.Buffer
	archive := zip.NewWriter(&out)
	for _, e := range entries {
		file, err := archive.Create(e.name)
		must(t, err)
		_, err = io.WriteString(file, e.body)
		must(t, err)
	}
	must(t, archive.Close())
	return out.Bytes()
}

func must(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

// releaseServer serves the files of release v1.2.3 and remembers what was asked for.
type releaseServer struct {
	*httptest.Server
	mu    sync.Mutex
	files map[string][]byte
	asked []string
	drop  int // this many archive downloads break off half way
}

func (s *releaseServer) requests() []string {
	s.mu.Lock()
	defer s.mu.Unlock()
	return append([]string(nil), s.asked...)
}

func (s *releaseServer) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	name := strings.TrimPrefix(r.URL.Path, "/v1.2.3/")
	s.mu.Lock()
	body, ok := s.files[name]
	s.asked = append(s.asked, name)
	broken := s.drop > 0 && name != sumsFile
	if broken {
		s.drop--
	}
	s.mu.Unlock()
	switch {
	case !ok:
		http.NotFound(w, r)
	case broken:
		w.Header().Set("Content-Length", "1000000")
		_, _ = w.Write(body[:len(body)/2])
	default:
		_, _ = w.Write(body)
	}
}

// newRelease starts a server with one archive and its SHA256SUMS.
func newRelease(t *testing.T, name string, archive []byte) *releaseServer {
	t.Helper()
	sum := sha256.Sum256(archive)
	server := &releaseServer{files: map[string][]byte{
		name:     archive,
		sumsFile: []byte("00ff  other.whl\n" + hex.EncodeToString(sum[:]) + "  " + name + "\n"),
	}}
	server.Server = httptest.NewServer(server)
	t.Cleanup(server.Close)
	return server
}

const linuxArchive = "gnost-1.2.3-linux-x64.tar.gz"

func linuxRelease(t *testing.T) *releaseServer {
	return newRelease(t, linuxArchive, tarball(t,
		entry{name: "gnost/", kind: tar.TypeDir},
		entry{name: "gnost/gnost", body: "the program"},
		entry{name: "gnost/_internal/lib.so", body: "a library"},
	))
}

// launcherFor is a launcher of version 1.2.3 for Linux with an empty cache and an empty PATH.
func launcherFor(t *testing.T, server *releaseServer) (*launcher, *bytes.Buffer) {
	t.Helper()
	log := &bytes.Buffer{}
	l := &launcher{
		version: "1.2.3", home: filepath.Join(t.TempDir(), "home"), goos: "linux", goarch: "amd64",
		client: newClient(), stderr: log, verbose: true,
	}
	if server != nil {
		l.baseURL = server.URL
	}
	return l, log
}

// fakeGnost puts a program on a new PATH folder that answers `gnost version`.
func fakeGnost(t *testing.T, version string) (dir, exe string) {
	t.Helper()
	if runtime.GOOS == "windows" {
		t.Skip("the fake program is a shell script")
	}
	dir = t.TempDir()
	exe = filepath.Join(dir, "gnost")
	must(t, os.WriteFile(exe, []byte("#!/bin/sh\necho 'gnost "+version+"'\n"), 0o755))
	return dir, exe
}
