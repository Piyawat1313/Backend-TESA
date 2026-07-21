package main

import "fmt"

var product = make(map[string]float32)

func main() {
	fmt.Println("product = ", product)

	// add data
	product["Macbook"] = 40000
	product["Iphone"] = 30000
	product["Ipad"] = 25000
	fmt.Println("product = ", product)

	// delete data
	delete(product, "Ipad")
	fmt.Println("product = ", product)

	// update
	product["Macbook2"] = 20000
	fmt.Println("product = ", product)

	//การเข้าถึง value ใน map
	value1 := product["Iphone"]
	fmt.Println("values = ", value1)

	courseName := map[string]string{"101": "Java", "102": "Python"}
	fmt.Println(courseName)
}
