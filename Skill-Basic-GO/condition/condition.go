package main

import "fmt"

var number int

func main() {
	fmt.Scanf("%d", &number)

	if number >= 80 {
		fmt.Println("A")
	} else if number >= 70 {
		fmt.Println("B")
	} else if number >= 60 {
		fmt.Println("C")
	} else if number >= 50 {
		fmt.Println("D")
	} else {
		fmt.Println("F")
	}
}
