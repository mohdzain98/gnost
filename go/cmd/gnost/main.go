// Command gnost runs GNOST, which explains a codebase and scores its quality.
//
// This is a launcher: it finds or downloads the gnost program of its own version and starts it.
// See https://gnost.readthedocs.io for what gnost does.
package main

import (
	"os"

	"github.com/mohdzain98/gnost/go/internal/launcher"
)

func main() {
	os.Exit(launcher.Main(os.Args[1:]))
}
