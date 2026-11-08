package main

import (
	"database/sql"
	"encoding/json"
	"log"
	"net/http"
	"os"
	"strconv"
	"sync"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
	"github.com/gin-gonic/gin"
	_ "modernc.org/sqlite"
)

// =====================================================================
// โครงสร้าง JSON จาก AI Engine (ชื่อ tag ต้องตรงกับ key ที่ Python ส่งมาทุกตัว)
// =====================================================================
type AlertPayload struct {
	EventID   string `json:"event_id"`
	CameraID  string `json:"camera_id"`
	Timestamp string `json:"timestamp"` // ISO 8601 เช่น "2026-07-10T14:20:00Z"
	AlertType string `json:"alert_type"`
	Object    struct {
		Class      string    `json:"class"`
		Confidence float64   `json:"confidence"`
		BBox       []float64 `json:"bbox"` // [x1, y1, x2, y2]
	} `json:"object"`
}

// In-Memory State (REQ-BE-02) ป้องกัน Data Race ด้วย RWMutex
type SystemState struct {
	sync.RWMutex
	Status      string // "NORMAL" หรือ "CRITICAL_ALERT"
	LastAlert   time.Time
	ActiveAlert *AlertPayload
}

const alertResetAfter = 5 * time.Second // ไม่มี alert ใหม่เกินเวลานี้ -> กลับเป็น NORMAL

var (
	db         *sql.DB
	insertStmt *sql.Stmt
	state      = SystemState{Status: "NORMAL"}
)

func getEnv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

// =====================================================================
// Database (REQ-BE-02)
// =====================================================================
func initDB() {
	var err error
	db, err = sql.Open("sqlite", getEnv("DB_PATH", "./alert.db"))
	if err != nil {
		log.Fatalf("Failed to open DB: %v", err)
	}
	// SQLite เขียนได้ทีละคน จำกัดไว้ 1 connection กัน error "database is locked"
	db.SetMaxOpenConns(1)

	// ชื่อคอลัมน์ต้องตรงกับใน INSERT และ SELECT ด้านล่างทุกตัว
	query := `
	CREATE TABLE IF NOT EXISTS alerts (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		event_id   TEXT,
		camera_id  TEXT,
		timestamp  TEXT,
		alert_type TEXT,
		class      TEXT,
		confidence REAL,
		bbox       TEXT,
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP
	);`
	if _, err := db.Exec(query); err != nil {
		log.Fatalf("Failed to create table: %v", err)
	}

	// Prepare ครั้งเดียวตอนเริ่ม แทนการ Prepare ใหม่ทุกข้อความ (ประหยัด memory/CPU)
	insertStmt, err = db.Prepare(`
		INSERT INTO alerts (event_id, camera_id, timestamp, alert_type, class, confidence, bbox)
		VALUES (?, ?, ?, ?, ?, ?, ?)`)
	if err != nil {
		log.Fatalf("Failed to prepare insert: %v", err)
	}
}

// =====================================================================
// MQTT Handlers (REQ-BE-01): แยก handler ตาม topic
// =====================================================================

// ข้อความแจ้งเตือน -> บันทึก DB + เปลี่ยนสถานะเป็น CRITICAL_ALERT
func onAlert(client mqtt.Client, msg mqtt.Message) {
	var p AlertPayload
	if err := json.Unmarshal(msg.Payload(), &p); err != nil {
		log.Printf("[ALERT] JSON ไม่ถูกต้อง: %v | raw=%s", err, msg.Payload())
		return
	}

	bboxJSON, _ := json.Marshal(p.Object.BBox)
	if _, err := insertStmt.Exec(p.EventID, p.CameraID, p.Timestamp, p.AlertType,
		p.Object.Class, p.Object.Confidence, string(bboxJSON)); err != nil {
		log.Printf("[ALERT] บันทึก DB ไม่สำเร็จ: %v", err)
	}

	state.Lock()
	state.Status = "CRITICAL_ALERT"
	state.LastAlert = time.Now()
	state.ActiveAlert = &p
	state.Unlock()

	log.Printf("[ALERT] %s | %s | %s (%.2f) on %s",
		p.EventID, p.AlertType, p.Object.Class, p.Object.Confidence, msg.Topic())
}

// ข้อมูลสถิติปกติ -> ไม่เปลี่ยนสถานะ ไม่บันทึกเป็น alert
func onTelemetry(client mqtt.Client, msg mqtt.Message) {
	log.Printf("[TELEMETRY] %s", msg.Payload())
}

func setupMQTT() mqtt.Client {
	opts := mqtt.NewClientOptions()
	opts.AddBroker(getEnv("MQTT_BROKER_URL", "tcp://mqtt-broker:1883"))
	// ClientID ต้องไม่ซ้ำ ถ้าซ้ำกับคนอื่นบน broker จะถูกเตะหลุดสลับกันไปมา
	opts.SetClientID("go_backend_" + strconv.FormatInt(time.Now().UnixNano(), 36))
	opts.SetAutoReconnect(true)
	opts.SetConnectRetry(true)
	opts.SetConnectRetryInterval(2 * time.Second)

	// Subscribe ใน OnConnect เพื่อให้ subscribe ใหม่อัตโนมัติทุกครั้งที่ reconnect
	opts.SetOnConnectHandler(func(c mqtt.Client) {
		log.Println("Connected to MQTT Broker!")
		if t := c.Subscribe("factory/alert/#", 1, onAlert); t.Wait() && t.Error() != nil {
			log.Printf("Subscribe alert failed: %v", t.Error())
		}
		if t := c.Subscribe("factory/telemetry", 0, onTelemetry); t.Wait() && t.Error() != nil {
			log.Printf("Subscribe telemetry failed: %v", t.Error())
		}
	})
	opts.SetConnectionLostHandler(func(c mqtt.Client, err error) {
		log.Printf("MQTT connection lost: %v (กำลังเชื่อมต่อใหม่...)", err)
	})

	client := mqtt.NewClient(opts)
	client.Connect() // ConnectRetry จะลองต่อเองเรื่อย ๆ จนกว่า broker พร้อม
	return client
}

// =====================================================================
// main
// =====================================================================
func main() {
	initDB()
	defer db.Close()

	setupMQTT()

	// Reset สถานะกลับเป็น NORMAL หากไม่มี Alert เข้ามาเกิน alertResetAfter
	go func() {
		ticker := time.NewTicker(1 * time.Second)
		defer ticker.Stop()
		for range ticker.C {
			state.Lock()
			if state.Status == "CRITICAL_ALERT" && time.Since(state.LastAlert) > alertResetAfter {
				state.Status = "NORMAL"
				state.ActiveAlert = nil
			}
			state.Unlock()
		}
	}()

	// REST API (REQ-BE-03)
	r := gin.Default()

	// CORS ให้หน้า Dashboard HTML เรียก API ได้
	r.Use(func(c *gin.Context) {
		c.Header("Access-Control-Allow-Origin", "*")
		c.Header("Access-Control-Allow-Methods", "GET, OPTIONS")
		if c.Request.Method == http.MethodOptions {
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	})

	// GET /api/v1/status/latest
	r.GET("/api/v1/status/latest", func(c *gin.Context) {
		state.RLock()
		resp := gin.H{
			"status":       state.Status,
			"active_alert": state.ActiveAlert,
		}
		if !state.LastAlert.IsZero() {
			resp["last_alert_time"] = state.LastAlert.UTC().Format(time.RFC3339)
		}
		state.RUnlock()
		c.JSON(http.StatusOK, resp)
	})

	// GET /api/v1/alerts?limit=10
	r.GET("/api/v1/alerts", func(c *gin.Context) {
		limit, err := strconv.Atoi(c.DefaultQuery("limit", "10"))
		if err != nil || limit < 1 {
			limit = 10
		}
		if limit > 100 {
			limit = 100
		}

		rows, err := db.Query(`
			SELECT event_id, camera_id, timestamp, alert_type, class, confidence, bbox
			FROM alerts ORDER BY id DESC LIMIT ?`, limit)
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
			return
		}
		defer rows.Close()

		results := []gin.H{} // เริ่มเป็น slice ว่าง จะได้ส่ง [] ไม่ใช่ null
		for rows.Next() {
			var eventID, cameraID, ts, alertType, class, bboxJSON string
			var conf float64
			if err := rows.Scan(&eventID, &cameraID, &ts, &alertType, &class, &conf, &bboxJSON); err != nil {
				log.Printf("Scan error: %v", err)
				continue
			}
			var bbox []float64
			_ = json.Unmarshal([]byte(bboxJSON), &bbox)

			results = append(results, gin.H{
				"event_id":   eventID,
				"camera_id":  cameraID,
				"timestamp":  ts,
				"alert_type": alertType,
				"class":      class,
				"confidence": conf,
				"bbox":       bbox,
			})
		}
		c.JSON(http.StatusOK, results)
	})

	r.Run(":" + getEnv("PORT", "8080"))
}
