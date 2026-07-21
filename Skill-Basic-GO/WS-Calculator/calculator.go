package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var reader = bufio.NewReader(os.Stdin)

func getInput(promt string) float64 {
	fmt.Printf("%v", promt)
	input, _ := reader.ReadString('\n')

	// แปลง string  เป็น float64
	value, err := strconv.ParseFloat(strings.TrimSpace(input), 64)

	if err != nil {
		message, _ := fmt.Scanf("%v must number only", promt)
		panic(message)
	}

	return value
}

func getOperator() string {
	fmt.Println("operator is (+ - * /)")
	op, _ := reader.ReadString('\n')

	return strings.TrimSpace(op)
}

func add(value1, value2 float64) float64 {
	return value1 + value2
}

func minus(n1, n2 float64) float64 {
	return n1 + n2
}

func multiply(n1, n2 float64) float64 {
	return n1 * n2
}

func divide(n1, n2 float64) float64 {
	if n1 != 0 && n2 != 0 {
		return n1 / n2
	}

	return 0.00
}

func main() {
	value1 := getInput(" value1 = ")
	value2 := getInput(" value2 = ")

	var result float64

	switch operator := getOperator(); operator {
	case "+":
		result = add(value1, value2)

	case "-":
		result = minus(value1, value2)

	case "*":
		result = multiply(value1, value2)

	case "/":
		result = divide(value1, value2)

	default:
		fmt.Println("wrong operator")
	}

	fmt.Println("Results: ", result)

}
