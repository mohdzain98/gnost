package sample

// expect: MNT-MANY-PARAMS
func build(a, b, c int, d, e string, f bool) {
	step()
}

// expect: MNT-MANY-PARAMS
func (s *sample) join(a, b, c, d, e int, rest ...string) {
	step()
}

// expect: MNT-MANY-PARAMS
func handler(int, int8, int16, int32, int64, string) {
	step()
}

func literal() {
	// expect: MNT-MANY-PARAMS
	add := func(a, b, c, d, e, f int) int { return a }
	add(1, 2, 3, 4, 5, 6)
}
