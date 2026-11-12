package main

import "fmt"

func setI(v1 int) {
	v1 = 0
}

func zeroPointer(i_pointer *int) {
	*i_pointer = 0
}

func main() {
	i := 1
	fmt.Println("I = ", i)

	setI(i)
	fmt.Println("I = ", i)

	zeroPointer(&i)
	fmt.Println("I = ", i)
	fmt.Println("I = ", &i)
}
