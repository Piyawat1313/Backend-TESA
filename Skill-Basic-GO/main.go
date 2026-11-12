package main

import "fmt"

var numberInt, numberInt2 int = 1000, 1000
var msg string = "Hello World"

var productName [4]string
var price [4]float32

func main() {
	fmt.Println(numberInt)
	fmt.Print(msg)

	fmt.Println(numberInt + numberInt2)

	fmt.Print(msg + "45454545")
	fmt.Println("My money = ", numberInt2)

	productName[0] = "Macbook"
	productName[1] = "Ipad"
	productName[2] = "Iphone"
	productName[3] = "Airpods"

	price := [4]float32{40000, 30000, 20000, 2000}
	fmt.Println(productName)
	fmt.Println(price)

}
