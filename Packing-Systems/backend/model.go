package main

import "time"

// DetectionLog โครงสร้างข้อมูลสำหรับบันทึกลง Database (Auto Migrate จะสร้างตารางให้เอง)
type DetectionLog struct {
	ID         uint    `gorm:"primaryKey"`
	Detected   string  `json:"detected"`
	Confidence float64 `json:"confidance"`
	CreateAt   time.Time
}
