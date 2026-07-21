package main

import "fmt"

var courseName []string

func main() {

	courseName = []string{"Java", "Python"}
	fmt.Println(courseName)

	// Add data
	courseName = append(courseName, "C", "C#", "HTML", "CSS", "JavaScript")
	fmt.Println(courseName)

	// select data
	courseWeb := courseName[4:7]
	fmt.Println(courseWeb)

	// เอาแค่ 4 ตัวแรก
	courseWeb = courseName[:4]
	fmt.Println(courseWeb)
}
