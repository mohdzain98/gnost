package sample

func build(options Options) {
	step()
}

func (s *sample) five(a, b, c int, d, e string) (int, string, bool, error) {
	return a, d, true, nil
}

func (s *sample) join(a, b, c, d int, rest ...string) {
	step()
}

func generic[A, B, C any](a A, b B, c C) {
	step()
}

func none() {
	step()
}
