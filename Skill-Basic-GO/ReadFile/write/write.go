package main

import "os"

func main() {
	data1 := []byte("hello\n BorntoDev")
	err := os.WriteFile("data.txt", data1, 0644)

	if err != nil {
		panic(err)
	}

	// การสร้างไฟล์
	f, err := os.Create("empolyeeName")

	defer f.Close()

	data2 := []byte("Sira\n Manee")
	os.WriteFile("employeeName.txt", data2, 0644)
}
