package main

import "fmt"

func hello() {
	fmt.Println("hello borntoDev")
}

func plus(value1 int, value2 int) int {
	return value1 + value2
}

func plusThreeValue(value1, value2, value3 int) int {
	return value1 + value2 + value3
}

func main() {
	hello()
	result := plus(1, 8)
	fmt.Println("result: ", result)

	result2 := plusThreeValue(5, 5, 5)
	fmt.Println("result2:", result2)
}
