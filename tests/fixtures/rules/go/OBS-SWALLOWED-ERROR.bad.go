package store

func save(c *counter) {
	err := write()
	// expect: OBS-SWALLOWED-ERROR
	if err != nil {
		c.missed++
	}
}

func all(names []string) {
	for _, name := range names {
		data, err := read(name)
		// expect: OBS-SWALLOWED-ERROR
		if err != nil {
			continue
		}
		use(data)
	}
}

func scoped(c *counter) error {
	// expect: OBS-SWALLOWED-ERROR
	if err := write(); err != nil {
		c.missed++
	}
	err := flush()
	return err
}

func overwritten(c *counter) error {
	err := write()
	// expect: OBS-SWALLOWED-ERROR
	if err != nil {
		c.missed++
	}
	err = flush()
	return err
}

func field(c *counter) {
	// expect: OBS-SWALLOWED-ERROR
	if c.readErr != nil && c.open {
		c.missed++
	}
}
