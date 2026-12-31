package sample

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
	return n
}
