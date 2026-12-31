package store

func readAll(paths []string, jobs chan job) {
	for _, path := range paths {
		f := open(path)
		// expect: ROB-DEFER-IN-LOOP
		defer f.Close()
	}
	for i := 0; i < 3; i++ {
		if i > 1 {
			// expect: ROB-DEFER-IN-LOOP
			defer release(i)
		}
	}
	for {
		select {
		case j := <-jobs:
			// expect: ROB-DEFER-IN-LOOP
			defer j.done()
		}
	}
}

func inLiteral(paths []string) {
	run(func() {
		for range paths {
			// expect: ROB-DEFER-IN-LOOP
			defer release(1)
		}
	})
}
