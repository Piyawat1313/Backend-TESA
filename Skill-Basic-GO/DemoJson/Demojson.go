package main

import (
	"encoding/json"
	"fmt"
)

type employee struct {
	Id           int
	EmployeeName string
	Tel          string
	Email        string
}

func main() {
	data, _ := json.Marshal(employee{101, "SSS III", "0000001111", "S@gmail.com"})
	fmt.Println(string(data))

}
