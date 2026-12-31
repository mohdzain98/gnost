package sample

// expect: MNT-DEEP-NESTING
func deep(a, b bool, n int, jobs chan int) int {
	if a {
		for b {
			switch n {
			case 1:
				select {
				case <-jobs:
					if n > 0 {
						return 1
					}
				}
			}
		}
	}
	return 0
}
