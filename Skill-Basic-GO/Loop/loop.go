package main

import "fmt"

const count = 15

func main() {
	i := 0
	for i < 10 {
		fmt.Println("I =", i)
		i++
	}

	fmt.Println("===================================")

	for j := 0; j < count; j++ {
		fmt.Println("J =", j)
	}

	fmt.Println("===================================")

	// infinite loop
	var input string
	for {
		fmt.Scanf("%s", &input)
		fmt.Println("Input =", input)

		if input == "exit" {
			break
		}
	}
}
