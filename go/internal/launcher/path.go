package launcher

import (
	"context"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"
)

const probeTimeout = 30 * time.Second

// onPath lists the gnost programs on the PATH, without this one. On Windows only .exe files count:
// passing arguments through a .cmd file is not safe.
func (l *launcher) onPath() []string {
	name := programName(l.goos)
	self := ownFile()
	var found []string
	for _, dir := range filepath.SplitList(l.path) {
		if !filepath.IsAbs(dir) {
			continue // never run a program because of the folder someone is in
		}
		exe := filepath.Join(dir, name)
		info, err := os.Stat(exe)
		if err != nil || !info.Mode().IsRegular() || (self != nil && os.SameFile(self, info)) {
			continue
		}
		if l.goos == "windows" || info.Mode()&0o111 != 0 {
			found = append(found, exe)
		}
	}
	return found
}

func ownFile() os.FileInfo {
	exe, err := os.Executable()
	if err != nil {
		return nil
	}
	info, err := os.Stat(exe)
	if err != nil {
		return nil
	}
	return info
}

func programName(goos string) string {
	if goos == "windows" {
		return "gnost.exe"
	}
	return "gnost"
}

// versionOf asks a program for its version ("gnost 0.12.0"); empty when it does not say.
func versionOf(exe string) string {
	ctx, cancel := context.WithTimeout(context.Background(), probeTimeout)
	defer cancel()
	cmd := exec.CommandContext(ctx, exe, "version")
	cmd.Env = append(os.Environ(), probeEnv+"=1", "GNOST_NO_UPDATE_CHECK=1")
	cmd.WaitDelay = time.Second
	out, err := cmd.Output()
	if err != nil {
		return ""
	}
	for _, line := range strings.Split(string(out), "\n") {
		if version, ok := strings.CutPrefix(strings.TrimSpace(line), "gnost "); ok {
			return strings.TrimSpace(version)
		}
	}
	return ""
}
