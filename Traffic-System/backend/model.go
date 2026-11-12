package main

import (
	"sync"
	"time"

	"github.com/gorilla/websocket"
)

// TrafficData โครงสร้างรองรับ JSON จากฝั่ง AI
type TrafficData struct {
	CameraID    string     `json:"camera_id"`
	Time        time.Time  `json:"timestamp"`
	Detections  Detections `json:"detections"`
	IsCongested bool       `json:"is_congested"`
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

// Hub give client connect websocket ทั้งหมด และกระจายข้อความออกไป
type Hub struct {
	mu     sync.Mutex
	client map[*websocket.Conn]bool
}
