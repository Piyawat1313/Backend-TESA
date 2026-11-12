package main

import (
	"encoding/json"
	"fmt"
	"log"

	mqtt "github.com/eclipse/paho.mqtt.golang"
	"github.com/gin-gonic/gin"
)

// ฟังก์ชั่นทำงานเมื่อมีข้อความวิ่งเข้ามา Topic
func makeMessageHandler(hub *Hub) mqtt.MessageHandler {
	return func(client mqtt.Client, msg mqtt.Message) {
		var data TrafficData

		if err := json.Unmarshal(msg.Payload(), &data); err != nil {
			log.Printf("Error parsing JSON: %v \n", err)
			return
		}

		data.IsCongested = data.Detections.Car > 5

		if data.IsCongested {
			fmt.Printf("%s[ALERT] Traffic Jam Detected at %s! (Car: %d, Motorcycle: %d)%s\n", ColorRed, data.CameraID, data.Detections.Car, data.Detections.Car, ColorReset)
		} else {
			fmt.Printf("%s[NORMAL] Traffic Jam Detected at %s! (Car: %d, Motorcycle: %d)%s\n", ColorGreen, data.CameraID, data.Detections.Car, data.Detections.Car, ColorReset)
		}

		outBytes, err := json.Marshal(data)
		if err != nil {
			log.Printf("Error marshaling for broadcast: %v\n", err)
			return
		}
		hub.Broadcast(outBytes)

	}
}

// WsHandler คืน gin.HandlerFunc สำหรับ upgrade connection เป็น WebSocket
func (h *Hub) WsHandler(c *gin.Context) {
	conn, err := upgrader.Upgrade(c.Writer, c.Request, nil)
	if err != nil {
		log.Printf("Upgrade error: %v\n", err)
		return
	}

	h.mu.Lock()
	h.client[conn] = true
	h.mu.Unlock()

	log.Println("Frontend client connected via Websocket")

	// อ่านค่าเรื่อยๆ เพื่อ detect ตอน client ปิดการเชื่อมต่อ (ไม่ได้ใช้ข้อมูลที่อ่านจริง)
	defer func() {
		h.mu.Lock()
		delete(h.client, conn)
		h.mu.Unlock()
		conn.Close()
		log.Println("Frontend client disconnected")
	}()

	for {
		if _, _, err := conn.ReadMessage(); err != nil {
			break
		}
	}
}
