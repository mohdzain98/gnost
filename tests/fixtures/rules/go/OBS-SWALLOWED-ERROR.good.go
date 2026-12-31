package store

import (
	"errors"
	"io"
	"log"
	"os"
	"runtime"
)

func returned() error {
	if err := write(); err != nil {
		return errSave
	}
	return nil
}

func panicked() {
	if err := write(); err != nil {
		panic("no disk")
	}
}

func exited() {
	if err := write(); err != nil {
		os.Exit(1)
	}
}

func fatal() {
	if err := write(); err != nil {
		log.Fatal("no disk")
	}
}

func goexit() {
	if err := write(); err != nil {
		runtime.Goexit()
	}
}

func logged() {
	if err := write(); err != nil {
		slog.Info("no disk")
	}
}

func handled(c *counter) {
	if err := write(); err != nil {
		c.setFailed(true)
	}
}

func mentioned(c *counter) {
	if err := write(); err != nil {
		c.last = err
	}
}

func inspected(c *counter) {
	if err := write(); err != nil && !errors.Is(err, io.EOF) {
		c.missed++
	}
}

func usedLater(c *counter) error {
	err := write()
	if err != nil {
		c.missed++
	}
	c.flush()
	return err
}

func usedInElse(c *counter) {
	if err := write(); err != nil {
		c.missed++
	} else {
		c.done(err)
	}
}

func named(c *counter) (data []byte, err error) {
	data, err = read("a")
	if err != nil {
		c.missed++
	}
	return
}

func commentOnly() {
	if err := write(); err != nil {
		// the cache is optional
	}
}

func notAnErr(c *counter) {
	if c.parent != nil {
		c.missed++
	}
}
