package tools

import (
	"context"
	"os/exec"
)

const listing = "ls -l"

func run(ctx context.Context, branch, program, script string) {
	exec.Command("git", "log", branch)
	exec.CommandContext(ctx, "git", "-c", branch)
	exec.Command("sh", "-c", "ls -l")
	exec.Command("sh", "-c", `ls -l`)
	exec.Command("sh", "-c", "ls "+"-l")
	exec.Command("sh", "-c", listing)
	exec.Command("sh", "-c", listing+" /tmp")
	exec.Command("bash", script)
	exec.Command(program, "-c", script)
}
