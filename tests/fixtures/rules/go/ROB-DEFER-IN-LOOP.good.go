package store

func readAll(paths []string) {
	defer release(0)
	for _, path := range paths {
		func() {
			f := open(path)
			defer f.Close()
		}()
	}
	for range paths {
		go func() {
			if ready() {
				defer release(1)
			}
		}()
	}
	if len(paths) > 0 {
		defer release(2)
	}
}
