## ผลการประเมินประสิทธิภาพโมเดล (Model Performance)
โมเดลผ่านการทำ Data Preprocessing, Outlier Removal (IQR) และ Feature Engineering โดยคำนวณจากอายุการใช้งานจริงของรถยนต์ (Car Age) ร่วมกับสเปคพื้นฐาน:
* **Algorithm:** `XGBoost Regressor`
* **R² Score (Accuracy):** `79.27% ~ 80.00%` (ผ่านเกณฑ์มาตรฐานความแม่นยำสำหรับการใช้งานจริง)
* **MAE (Mean Absolute Error):** `± 1,938.69 THB` (ความคลาดเคลื่อนเฉลี่ยในการทำนายราคา)

---

## 🛠️ โครงสร้างไฟล์ในระบบ (Project Structure)
```text
├── models/
│   └── car_price_model.joblib   # โมเดลสมอง AI ที่ผ่านการ Train เรียบร้อยแล้ว
├── app.py                       # เซิร์ฟเวอร์ API สำหรับให้บริการทำนายราคา (Port 5000)
├── train_model.py               # สคริปต์สำหรับฝึกสอนและสร้างโมเดลใหม่ (Training Pipeline)
├── requirements.txt             # รายชื่อ Libraries ที่จำเป็นทั้งหมด
└── README.md                    # เอกสารคู่มือการเชื่อมต่อระบบ
```

# 🚀 คู่มือการตั้งค่าและเปิดเซิร์ฟเวอร์ (สำหรับ Backend Developer)

### 1. โคลนโปรเจกต์ลงเครื่อง (Clone Repository)
```bash
git clone [https://github.com/pathornn/TESA-Small-Project.git](https://github.com/pathornn/TESA-Small-Project.git)
cd TESA-Small-Project
```
### 2. ติดตั้ง Python Librariesสร้าง Environment และติดตั้งแพ็กเกจตามรายการ:
```bash
pip install -r requirements.txt
```
### 3. เปิดรัน Micro-API Serverเปิดเซิร์ฟเวอร์ให้ออนไลน์ที่ Port 5000 ตามข้อตกลงของระบบ:
```bash
uvicorn app:app --host 0.0.0.0 --port 5000
```
หมายเหตุ: เมื่อรันสำเร็จ เซิร์ฟเวอร์จะสแตนด์บายรอรับ Request จาก Go Backend อยู่ที่ URL: http://localhost:5000🔌 

---
## คู่มือการเชื่อมต่อ API (API Specification & Contract)
เมื่อ Go Backend ได้รับข้อมูลสเปครถยนต์จากผู้ใช้งานหน้าเว็บ ให้ใช้ Go ทำการยิง HTTP Request มายัง Micro-API ตัวนี้เพื่อขอราคาประเมินกลาง
* **Endpoint URL: http://localhost:5000/predict
* **HTTP Method: POST
* **Header: Content-Type: application/json

### 📥 1. โครงสร้างข้อมูลที่ต้องส่งเข้ามา (Request Payload JSON)
```json
{
  "brand": "Toyota",
  "model_name": "Camry",
  "year": 2019,
  "mileage": 45000,
  "engine_size": 1800,
  "fuel_type": "Petrol",
  "transmission": "Automatic"
}
```
📌 รายละเอียดตารางตัวแปร (Field Descriptions)
| Field | Type | Example | Rules / Validation |
| :--- | :--- | :--- | :--- |
| `brand` | string | `"Toyota"` | ยี่ห้อรถยนต์ (Make) |
| `model_name` | string | `"Camry"` | รุ่นย่อยของรถยนต์ (Model) |
| `year` | integer | `2019` | ปี ค.ศ. ที่จดทะเบียน (1900 - 2026) |
| `mileage` | float | `45000.0` | เลขไมล์สะสมกิโลเมตร (ต้องมากกว่าหรือเท่ากับ 0) |
| `engine_size` | float | `1800.0` | ขนาดเครื่องยนต์ ซีซี (ต้องมากกว่าหรือเท่ากับ 0) |
| `fuel_type` | string | `"Petrol"` | ประเภทน้ำมันเชื้อเพลิง |
| `transmission` | string | `"Automatic"` | ระบบเกียร์ |

### 2. โครงสร้างผลลัพธ์ที่ตอบกลับไปให้ Go (Response JSON)เมื่อประมวลผลผ่านสมการโมเดลสำเร็จ Python API จะคืนค่า HTTP Status 200 OK พร้อมตัวเลขราคากลางกลับไปให้:
```json
{
  "estimated_price": 485000.00
}
```

## ตัวอย่างโค้ดการเชื่อมต่อ (Integration Guide)
คุณสามารถนำโค้ดภาษา Go ด้านล่างนี้ไปปรับใช้ใน Service หรือ Repository Layer ของคุณ เพื่อยิง Request มาหา AI Engine และรับค่าไปประกอบ Final Response ได้ทันที:
```go
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
)

// 1. กำหนด Struct สำหรับส่งข้อมูลไปให้ Python AI Engine
type AIPredictRequest struct {
	Brand        string  `json:"brand"`
	ModelName    string  `json:"model_name"`
	Year         int     `json:"year"`
	Mileage      float64 `json:"mileage"`
	EngineSize   float64 `json:"engine_size"`
	FuelType     string  `json:"fuel_type"`
	Transmission string  `json:"transmission"`
}

// 2. กำหนด Struct สำหรับรับข้อมูลราคากลับมาจาก Python
type AIPredictResponse struct {
	EstimatedPrice float64 `json:"estimated_price"`
}

// 3. กำหนด Struct สำหรับส่ง Final Response กลับหา Client หน้าเว็บ (REQ-INT-02)
type FinalClientResponse struct {
	Status string `json:"status"`
	Data   struct {
		EstimatedPriceTHB float64 `json:"estimated_price_thb"`
		Currency          string  `json:"currency"`
	} `json:"data"`
}

func main() {
	// จำลองข้อมูลที่รับมาจากผู้ใช้
	reqBody := AIPredictRequest{
		Brand:        "Toyota",
		ModelName:    "Camry",
		Year:         2019,
		Mileage:      45000.0,
		EngineSize:   1800.0,
		FuelType:     "Petrol",
		Transmission: "Automatic",
	}

	jsonData, err := json.Marshal(reqBody)
	if err != nil {
		fmt.Printf("Error marshaling JSON: %v\n", err)
		return
	}

	// ยิง POST Request ไปที่ Python AI Server (Port 5000)
	aiServiceURL := "http://localhost:5000/predict"
	resp, err := http.Post(aiServiceURL, "application/json", bytes.NewBuffer(jsonData))
	if err != nil {
		fmt.Printf("Error calling AI Service: %v\n", err)
		return
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		fmt.Printf("AI Service returned status: %d\n", resp.StatusCode)
		return
	}

	// อ่านค่า JSON ที่ Python ตอบกลับมา
	bodyBytes, _ := io.ReadAll(resp.Body)
	var aiResp AIPredictResponse
	json.Unmarshal(bodyBytes, &aiResp)

	// ห่อหุ้มเป็น Final Response ส่งให้ Client
	finalRes := FinalClientResponse{
		Status: "success",
	}
	finalRes.Data.EstimatedPriceTHB = aiResp.EstimatedPrice
	finalRes.Data.Currency = "THB"

	// แสดงผลลัพธ์
	output, _ := json.MarshalIndent(finalRes, "", "  ")
	fmt.Println(string(output))
}
```
## การทดสอบ API เบื้องต้นผ่านเว็บ (Interactive Docs)
ทีม Backend สามารถเข้าใช้งานหน้า UI จำลองการยิง Request เพื่อทดสอบค่าก่อนเขียนโค้ด Go เชื่อมต่อจริงได้ที่:
* Swagger UI: http://localhost:5000/docs
* ReDoc: http://localhost:5000/redoc
