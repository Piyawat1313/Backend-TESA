package main

import "fmt"

var inp string

func main() {
	fmt.Scanf("%s", &inp)

	switch inp {
	case "blue":
		fmt.Println("#0000FF")

	case "green":
		fmt.Println("#008000")

	case "pink":
		fmt.Println("#FFC0CB")

	case "yellow":
		fmt.Println("#FFFF00")

	default:
		fmt.Println("No color")
	}
}
