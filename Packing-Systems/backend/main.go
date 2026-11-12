package main

import (
	"encoding/json"
	"fmt"
	"log"
	"os"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

func main() {

	// connect to database
	_ = os.Mkdir("data", os.ModePerm)
	initDB()

	// setting and connect to MQTT Broker
	broker := os.Getenv("MQTT_BROKER_URL")

	if broker == "" {
		broker = "tcp://localhost:1883" // fallback สำหรับรันบนเครื่อง
	}

	opts := mqtt.NewClientOptions().AddBroker(broker)
	opts.SetClientID("go_backend_subsciber")

	// ฟะงก์ชั่นจะทำงานก็ต่อเมื่อมีข้อความส่งมา
	opts.SetDefaultPublishHandler(func(client mqtt.Client, msg mqtt.Message) {
		fmt.Printf("Received message on topic: %s\n", msg.Topic())

		// แปลง json เป็น string จาก MQTT เข้า Struct
		var logData DetectionLog
		err := json.Unmarshal(msg.Payload(), &logData)

		if err != nil {
			fmt.Printf("Error parsing JSON: %v\n", err)
			return
		}

		// บันทึกลง SQLite
		result := db.Create(&logData)

		if result.Error != nil {
			fmt.Printf("Error saving to DB: %v\n", result.Error)
		} else {
			fmt.Printf("Successfully saved: %s (Conf: %.2f) to DB\n", logData.Detected, logData.Confidence)
		}
	})

	client := mqtt.NewClient(opts)

	if token := client.Connect(); token.Wait() && token.Error() != nil {
		log.Fatalf("MQTT Connection Error: %v", token.Error())
	}

	// Subsciber ไปยัง Topic ที่ตกลงกับฝั่ง AI
	topic := "gate/inspection/plate"

	if token := client.Subscribe(topic, 1, nil); token.Wait() && token.Error() != nil {
		log.Fatalf("MQTT Subsciber Error: %v", token.Error())
	}
	fmt.Printf("Subscibed to topic: %s\n", topic)

	// Allow origins

	// บล็อกการทำงานไว้ไม่ให้โปรแกรมปิดตัวเอง (กรณีไม่มี Gin ให้เปิด select{})
	select {}
}
