package launcher

import (
	"errors"
	"os"
	"os/exec"
	"os/signal"
)

// start runs gnost with the same streams and returns its exit code. If the launcher itself is killed,
// gnost can outlive it; `gnost mcp` still ends then, because its stdin closes.
func start(exe string, args []string) (int, error) {
	// Ctrl+C reaches gnost too; the launcher waits for it to end.
	signal.Notify(make(chan os.Signal, 1), os.Interrupt)
	cmd := exec.Command(exe, args...)
	cmd.Stdin, cmd.Stdout, cmd.Stderr = os.Stdin, os.Stdout, os.Stderr
	err := cmd.Run()
	var exit *exec.ExitError
	if errors.As(err, &exit) {
		return exit.ExitCode(), nil
	}
	return 0, err
}
