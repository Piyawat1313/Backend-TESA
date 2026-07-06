package main

// CarInput สำหรับข้อมูลจาก Client และทำ Data Validation ไปในตัว
// binding:"required"=ห้ามว่าง, gte=0 ต้องมีค่ามากกว่าหรือเท่ากับ 0
type CarInput struct {
	Brand        string  `json:"brand" binding:"required"`
	Model        string  `json:"model_name" binding:"required,gte=0"`
	Year         int     `json:"year" binding:"required,gte=1900"`
	Mileage      float64 `json:"mileage" binding:"required,gte=0"`
	EngineSize   float64 `json:"engine_size" binding:"required,gte=0"`
	FuelType     string  `json:"fuel_type" binding:"required,gte=0"`
	Transmission string  `json:"transmission" binding:"required,gte=0"`
}

// Python Response สำหรับข้อมูลตอบกลับจาก Python ML
type PythonResponse struct {
	EstimatedPrice float64 `json:"estimated_price"`
}

// Client Response โครงสร้าง JSON ผลลัพธิ์สุดท้ายที่จะส่งคืนให้กลับ Client
type PriceData struct {
	EstimatedPriceThb float64 `json:"estimated_price_thb"`
	Currency          string  `json:"currency"`
}

type ClientResponse struct {
	Status string    `json:"status"`
	Data   PriceData `json:"data"`
}
