package fixtures

func Nested4(items []int, a, b int) int {
	for _, i := range items {
		if i > a {
			for j := 0; j < i; j++ {
				if j > b {
					return j
				}
			}
		}
	}
	return 0
}
