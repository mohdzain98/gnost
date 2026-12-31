package sample

func fourLevels(a, b bool, n int) int {
	for a {
		if b {
			switch n {
			case 1:
				if n > 0 {
					return 1
				}
			}
		}
	}
	return 0
}

func grade(n int) string {
	if n > 90 {
		return "a"
	} else if n > 80 {
		return "b"
	} else if n > 70 {
		return "c"
	} else if n > 60 {
		return "d"
	} else if n > 50 {
		return "e"
	} else if n > 40 {
		return "f"
	}
	return "g"
}

func callback(a, b bool) {
	for a {
		if b {
			for a {
				run(func() {
					if a {
						for b {
							step()
						}
					}
				})
			}
		}
	}
}
