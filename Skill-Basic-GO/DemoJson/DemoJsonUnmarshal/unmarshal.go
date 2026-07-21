package main

import (
	"encoding/json"
	"fmt"
	"log"
)

type employee struct {
	Id           int
	EmployeeName string
	Tel          string
	Email        string
}

func main() {

	e := employee{}

	err := json.Unmarshal([]byte(`{"ID": 101, "EmployeeName" : "SSSS", "Tel" : "0456544444", "Email": "s@gmail.com"}`), &e)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(e.EmployeeName)
}
