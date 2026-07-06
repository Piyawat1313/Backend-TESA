package main

import (
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

func main() {

	// ดึงค่า MQTT Broker URL จาก Environment Variable สำหรับ Docker
	brokerURL := os.Getenv("MQTT_BROKER_URL")

	//ถ้าหาไม่เจอ
	if brokerURL == "" {
		brokerURL = "tcp://localhost:1883" // fallback กลับไปใช้ localhost เหมือนเดิม
	}

	opts := mqtt.NewClientOptions()
	opts.AddBroker(brokerURL)
	opts.SetClientID("go_backend_subsciber")

	// ตั้งค่าเพื่อให้ระบบทนทาน
	opts.SetAutoReconnect(true)
	opts.SetMaxReconnectInterval(5 * time.Second)

	// กำหนดฟังก์ชั่นเมื่อเชื่อมต่อสำเร็จ
	opts.OnConnect = func(client mqtt.Client) {
		log.Println("Connected to MQTT Broker successfully!")

		// ทำการ subsciber เมื่อต่อติด
		topic := "traffic/gate-1"
		if token := client.Subscribe(topic, 1, messagePubHandler); token.Wait() && token.Error() != nil {
			log.Printf("Subscribe failed: %v\n", token.Error())
		} else {
			log.Printf("Subscribed to topic: %s\n", topic)
		}
	}

	opts.OnConnectionLost = func(client mqtt.Client, err error) {
		log.Printf("Connection lost: %v. Retrying...\n", err)
	}

	// เริ่มต้นเชื่อมต่อระบบเชื่อมโยง
	client := mqtt.NewClient(opts)
	if token := client.Connect(); token.Wait() && token.Error() != nil {
		log.Printf("Initial connection failed: %v. Will keep retrying...\n", token.Error())
	}

	// ป้องกันไม่ให้โปรแกรมปิดตัวเอง
	keepAlive := make(chan os.Signal, 1)
	signal.Notify(keepAlive, os.Interrupt, syscall.SIGTERM)

	go func() {
		<-keepAlive
		log.Println("Shutting down gracefully...")
		client.Disconnect(250)
		os.Exit(0)
	}()

	log.Println("Go Backend is running and waiting for messages...")
	select {} //ตรึง Process ค้างคืนไว้ ดักฟังค่าได้ตลอดเวลา
}
