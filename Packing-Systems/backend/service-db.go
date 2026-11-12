package main

import (
	"fmt"
	"log"

	"gorm.io/driver/sqlite"
	"gorm.io/gorm"
)

var db *gorm.DB

func initDB() {
	var err error

	// สร้างข้อมูลชื่อ text.db (ในอนาคตจะเชื่อมกับ Docker volume เพื่อไม่ให้ข้อมูลหาย)
	db, err = gorm.Open(sqlite.Open("data/records.db"), &gorm.Config{})

	if err != nil {
		log.Fatalf("Failed to connect database: %v", err)
	}

	// สร้าง Table อัติโนมัติ จากโครงสร้างข้อมูล DetectionLog
	db.AutoMigrate(&DetectionLog{})
	fmt.Println("Database migrated successfuly!")
}
