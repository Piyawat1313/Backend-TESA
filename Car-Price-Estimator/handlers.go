package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
)

func predictPriceHandler(c *gin.Context) {
	var input CarInput

	// Data Validation
	// Shoulder-check ตรวจสอบความถูกต้องของข้อมูลผ่าน Gin Binding
	if err := c.ShouldBindJSON(&input); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{
			"status":  "error",
			"error":   "ข้อมูลไม่ถูกต้องหรือใส่ค่าไม่ครบถ้วน (ตัวเลขห้ามติดลบ และ ปีต้องสมเหตุสมผล)",
			"details": err.Error(),
		})
		return
	}

	// check ปีจดทะเบียน ไม่ควรเกินปีปัจจุบัน
	currentYear := time.Now().Year()
	if input.Year > currentYear+1 {
		c.JSON(http.StatusBadRequest, gin.H{
			"status": "error",
			"error":  fmt.Sprintf("ปีที่จดทะเบียนห้ามเกินปี %d", currentYear+1),
		})
		return
	}

	// การสื่อสารระหว่าง Model
	pythonURL := "http://localhost:5000/predict" // สำหรับเครื่องตัวเอง
	// แปลงข้อมูล input เป็น JSON String เพื่อส่งต่อ
	jsonData, err := json.Marshal(input)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status": "error",
			"error":  "Internal server error (Marshal)",
		})
		return
	}

	// ส่ง http POST Requset ไปหา model Python
	resp, err := http.Post(pythonURL, "application/json", bytes.NewBuffer(jsonData))
	if err != nil {
		c.JSON(http.StatusServiceUnavailable, gin.H{
			"status": "error",
			"error":  "ไม่สามารถเชื่อมต่อกับระบบ AI engine ได้",
		})
		return
	}

	defer resp.Body.Close()

	// ตรวจสอบว่าฝั่ง Model ตอบกลับสำเร็จหรือไม่
	if resp.StatusCode != http.StatusOK {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status": "error",
			"error":  "เกิดข้อผิดพลาดจากฝั่ง AI Engine",
		})
		return
	}

	// แกะกล่องข้อมูล (Decode JSON) ที่ได้มาจาก Model
	var pyResult PythonResponse
	if err := json.NewDecoder(resp.Body).Decode(&pyResult); err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status": "error",
			"error":  "Internal server error",
		})
		return
	}

	// จัด Format Json ตอบกลับไปยัง Client
	response := ClientResponse{
		Status: "success",
		Data: PriceData{
			EstimatedPriceThb: pyResult.EstimatedPrice,
			Currency:          "THB",
		},
	}
	c.JSON(http.StatusOK, response)
}
