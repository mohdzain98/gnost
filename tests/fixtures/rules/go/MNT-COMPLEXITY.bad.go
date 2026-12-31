package sample

// expect: MNT-COMPLEXITY
func classify(n int, ready, open bool, jobs chan int) int {
	if ready && open || n < 0 {
		return 0
	}
	for n > 100 {
		n /= 2
	}
	switch n {
	case 1:
		n++
	case 2, 3:
		n--
	case 4:
		n = 0
	default:
		n = 9
	}
	select {
	case n = <-jobs:
	case jobs <- n:
	default:
	}
	if n == 7 {
		return 1
	}
	return n
}

// expect: MNT-COMPLEXITY
func (s *sizer) size(value any) int {
	switch value.(type) {
	case int8:
		return 1
	case int16:
		return 2
	case int32:
		return 3
	case int64:
		return 4
	case uint8:
		return 5
	case uint16:
		return 6
	case uint32:
		return 7
	case uint64:
		return 8
	case float32:
		return 9
	case float64:
		return 10
	}
	return 0
}
