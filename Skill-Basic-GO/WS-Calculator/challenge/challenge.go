package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

var number [5]int

const count = 5

var result int
var reader = bufio.NewReader(os.Stdin)

func getOperator() string {
	input, _ := reader.ReadString('\n')

	return strings.TrimSpace(input)
}

func add(value1, value2 int) int {
	return value1 + value2
}

func minus(n1, n2 int) int {
	return n1 + n2
}

func multiply(n1, n2 int) int {
	return n1 * n2
}

func divide(n1, n2 int) int {
	if n1 != 0 && n2 != 0 {
		return n1 / n2
	}

	return 0.00
}

func main() {

	fmt.Println("คุณต้องการคำนวณเลขกี่ตัว: ")
	fmt.Scanf("%d")

}
