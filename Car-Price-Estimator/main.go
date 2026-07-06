package main

import (
	"fmt"

	"github.com/gin-gonic/gin"
)

func main() {

	// ตั้งค่า server พื้นฐานด้วย Gin
	r := gin.Default()

	// สร้าง Endpoint Post /api/v1/predict-price
	r.POST("/api/v1/predict-price", predictPriceHandler)

	// รัน server port 8080
	fmt.Println("Backend Server is Running on port : 8080...")
	r.Run(":8080")
}
