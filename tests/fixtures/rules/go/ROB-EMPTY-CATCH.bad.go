package store

func load(c *client) {
	_, err := read()
	// expect: ROB-EMPTY-CATCH
	if err != nil {
	}

	// expect: ROB-EMPTY-CATCH
	if _, readErr := read(); readErr != nil {
	}

	// expect: ROB-EMPTY-CATCH
	if c.err != nil && c.open {
	}

	for {
		err2 := write()
		// expect: ROB-EMPTY-CATCH
		if (err2 != nil) || c.closed {
		}
	}
}
