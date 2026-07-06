package main

import (
	"encoding/json"
	"fmt"
	"log"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

// ฟังก์ชั่นทำงานเมื่อมีข้อความวิ่งเข้ามา Topic
var messagePubHandler mqtt.MessageHandler = func(client mqtt.Client, msg mqtt.Message) {
	var data TrafficData

	// Parse JSON
	err := json.Unmarshal(msg.Payload(), &data)
	if err != nil {
		log.Printf("Error parsing JSON: %v \n", err)
		return
	}

	// logic การประมวลผลและการแจ้งเตือนแบบ RealTime
	if data.Detections.Car > 5 {
		fmt.Printf("%s[ALERT] Traffic Jam Detected at %s! (Cars: %d, Motorcycle: %d)%s\n", ColorRed, data.CameraID, data.Detections.Car, data.Detections.Motorcycle, ColorReset)
	} else {
		fmt.Printf("%s[NORMAL] Traffic Flowing smoothly at %s (Cars: %d Person: %d)%s\n", ColorGreen, data.CameraID, data.Detections.Car, data.Detections.Person, ColorReset)
	}
}
