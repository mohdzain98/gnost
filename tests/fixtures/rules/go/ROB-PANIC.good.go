package store

func init() {
	if registry == nil {
		panic("no registry")
	}
}

func MustOpen(path string) *Store {
	s, err := Open(path)
	if err != nil {
		panic(err)
	}
	return s
}

func mustParse(text string) int {
	return parse(text, func(err error) {
		panic(err)
	})
}

func guarded(work func()) {
	defer func() {
		if r := recover(); r != nil {
			cleanup()
			panic(r)
		}
	}()
	work()
}

func name(kind int) string {
	switch kind {
	case 1:
		return "one"
	case 2:
		return "two"
	}
	panic("unreachable")
}

func label(kind int) string {
	if kind == 1 {
		return "one"
	}
	panic("store: Unreachable kind")
}

func method(alarm *Alarm) {
	alarm.panic("smoke")
}
