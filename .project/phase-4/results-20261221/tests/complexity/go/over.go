package fixtures

func Over(items []int, a, b, c int) int {
	n := 0
	for _, i := range items {
		if i > a {
			for j := 0; j < i; j++ {
				if j > b && j != c {
					for n < j {
						if n%2 != 0 {
							n++
						} else if n%3 != 0 {
							n += 2
						} else if n%5 != 0 {
							n += 3
						} else {
							n += 4
						}
					}
				}
			}
		} else if i == b {
			n++
		} else if i == c {
			n += 2
		}
	}
	return n
}
