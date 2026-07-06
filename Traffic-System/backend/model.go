package main

import "time"

// TrafficData โครงสร้างรองรับ JSON จากฝั่ง AI
type TrafficData struct {
	CameraID   string     `json:"gate_id"`
	Time       time.Time  `json:"timestamp"`
	Detections Detections `json:"detections"`
}

// โครงสร้างประเภทรถ
type Detections struct {
	Car        int `json:"car"`
	Motorcycle int `json:"motorcycle"`
	Person     int `json:"person"`
}

// โค้ดสีสำหรับพิม Terminal
const (
	ColorReset = "\033[0m"
	ColorRed   = "\033[31;1m"
	ColorGreen = "\033[32;1m"
)
