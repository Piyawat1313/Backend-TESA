package main

import "fmt"

type employee struct {
	employeeId   string
	employeeName string
	phone        string
}

func main() {
	employee1 := employee{
		employeeId:   "101",
		employeeName: "mena",
		phone:        "123456789",
	}
	fmt.Println("employee1 : ", employee1)

	// การใช้งาน struct ร่วมกับอาเรย์
	employeeList := [3]employee{}

	employeeList[0] = employee{
		employeeId:   "101",
		employeeName: "pryuth",
		phone:        "000000000",
	}

	employeeList[1] = employee{
		employeeId:   "102",
		employeeName: "prwit",
		phone:        "000000001",
	}

	employeeList[2] = employee{
		employeeId:   "103",
		employeeName: "prawena",
		phone:        "000000002",
	}
	fmt.Println("EmployeeList:", employeeList)

	//การใช้งาน struct ร่วมกับ Slice
	employeeList2 := []employee{}
	employee2 := employee{
		employeeId:   "101",
		employeeName: "M",
		phone:        "123456789",
	}
	employeeList2 = append(employeeList2, employee2)
	fmt.Println("employee =", employeeList2)
}
