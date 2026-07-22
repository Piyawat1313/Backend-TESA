package main

import (
	"database/sql"
	"fmt"
	"log"
	"net/http"
	"time"

	_ "github.com/go-sql-driver/mysql"
)

func query(db *sql.DB) {
	var user Alldata

	query := "SELECT id, Fname, Lname, tel FROM Alldata WHERE id = ?"
	if err := db.QueryRow(query, 1).Scan(&user.Id, &user.Fname, &user.Lname, &user.Tel); err != nil {
		log.Fatal(err)
	}

	fmt.Printf("Results: ID = %d, F_name = %s, L_name = %s, Tel = %s\n", user.Id, user.Fname, user.Lname, user.Tel)

}

var Db *sql.DB

const allDataPath = "all-data"
const basePath = "/api"

func setupDB() {
	var err error
	Db, err = sql.Open("mysql", "root:root@tcp(127.0.0.1:3307)/mydata")

	if err != nil {
		fmt.Println("Fail to Connect")
		log.Fatal(err)
	} else {
		fmt.Println("Connect successfully")
	}
	Db.SetConnMaxLifetime(time.Minute * 3)
	Db.SetMaxOpenConns(10)
	Db.SetMaxIdleConns(10)
}

func SetupRoutes(apiBasePath string) {
	AlldataHandlers := http.HandlerFunc(handleAlldatas)

	AlldataHandler := http.HandlerFunc(handleAlldata)

	http.Handle(fmt.Sprintf("%s/%s", apiBasePath, allDataPath), corsMiddleware(AlldataHandlers))

	http.Handle(fmt.Sprintf("%s/%s/", apiBasePath, allDataPath), corsMiddleware(AlldataHandler))
}

func main() {
	setupDB()
	SetupRoutes(basePath)
	log.Fatal(http.ListenAndServe(":5000", nil))
}
