//go:build !windows

package launcher

import (
	"os"
	"syscall"
)

// start replaces this process with gnost, so signals, streams and the exit code are its own.
// It returns only when that fails.
func start(exe string, args []string) (int, error) {
	return 1, syscall.Exec(exe, append([]string{exe}, args...), os.Environ())
}
