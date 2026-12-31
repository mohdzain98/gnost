package tools

import (
	"context"
	"fmt"
	"os/exec"
)

func run(ctx context.Context, dir, script string) {
	// expect: ROB-UNSAFE-EXEC
	exec.Command("sh", "-c", "ls "+dir)
	// expect: ROB-UNSAFE-EXEC
	exec.CommandContext(ctx, "/bin/bash", "-lc", script)
	// expect: ROB-UNSAFE-EXEC
	exec.Command("cmd", "/C", fmt.Sprintf("dir %s", dir))
	// expect: ROB-UNSAFE-EXEC
	exec.Command("powershell.exe", "-Command", script)
	// expect: ROB-UNSAFE-EXEC
	exec.Command("zsh", "-c", script)
}
