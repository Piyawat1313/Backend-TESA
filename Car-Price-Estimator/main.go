package main

import (
	"fmt"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

func main() {

	// ตั้งค่า server พื้นฐานด้วย Gin
	r := gin.Default()

	// ตั้งค่า CORS Middleware ก่อนเริ่มประกาศ Route
	r.Use(cors.New(cors.Config{
		AllowOrigins:     []string{"http://localhost:5173"},
		AllowMethods:     []string{"POST", "GET", "OPTIONS", "PUT", "DELETE"},
		AllowHeaders:     []string{"Origin", "Content-Type", "Authorization"},
		ExposeHeaders:    []string{"Content-Length"},
		AllowCredentials: true,
	}))

	// สร้าง Endpoint Post /api/v1/predict-price
	r.POST("/api/v1/predict-price", predictPriceHandler)

	// รัน server port 8080
	fmt.Println("Backend Server is Running on port : 8080...")
	r.Run(":8080")
}
