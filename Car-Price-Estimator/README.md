# start Project
```
go mod init car-price-estimator
```
- คำสั่งเริ่มต้นในการเขียนภาษา GO เอาไว้สร้างระบบจัดการ Library หรือ dependency 
- car-price-estimator --> คือชื่อ modules
#
```
go get github.com/gin-gonic/gin
```
- การโหลดเครื่องมือสำเร็จรูปมาใช้ในโปรเจค GO 
- Gin --> เป็น Framework ช่วยสร้าง web API  backend Server ได้ง่ายและเร็วขึ้น
- มันจะดาวโหลดโค้ดสำเร็จรูปทั้งหมดของ GIN มาจาก Github



# อธิบายส่วนต่างๆของ Code
- ###### binding:"required,gte=0" --> เป็น feature ของ Gin ทำหน้าที่ตรวจเช็คข้อมูลให้เราอัตโนมัติ 
- ###### ShouldBindJSON --> ดัก Error มันจะส่ง status 400 Bad Request กลับไป
- ###### http.Post() --> เป็นสะพานเชื่อมต่อ คล้ายๆที่เราทำ REST Api ทำเพื่อให้ฝั่งเราสามารถคุยกับฝั่ง Python ได้
- ###### json.NewDecoder --> ทำหน้าที่แกะราคา จาก model เพื่อเอาใส่ใน format ClientResponse  เพื่อตอบกลับลูกค้า


# วิธีการรัน Server 
```
go run main.go
```
- สำหรับcode ที่รวมทุกอย่างอยู่ใน main หมดแล้ว
# 

```
go run .
```
- เป็นการรันทั้งหมดในโฟลเดอร์
- . --> ดึงไฟล์ทั้งหมดในโฟลเดอร์นี้มารวมกัน 


#
```
go run main.go handlers.go model.go
```
- เราสามารถรันโดยการเขียนชื่อไฟล์ลงไปได้ วิธีการรันแบบนี้เหมือนกันข้างบน



# 1. โครงสร้างข้อมูลที่ทำการส่งข้อมูลไป
```
{
  "brand": "Toyota",
  "model_name": "Camry",
  "year": 2019,
  "mileage": 45000.0,
  "engine_size": 1800.0,
  "fuel_type": "Petrol",
  "transmission": "Automatic"
}
```

# 2. ผลลัพธิ์ที่ได้หลังจากส่งข้อมูลไป
```
{
    "status": "success",
    "data": {
        "estimated_price_thb": 34723.52,
        "currency": "THB"
    }
}
```

# 3. เมื่อส่งข้อมูลที่ไม่ถูกต้องเช่นตัวเลขติดลบ หรือ ปีที่ไม่ได้เริ่มต้นด้วย 1900 ผลที่ได้จะได้แบบนี้ 
```
{
    "details": "Key: 'CarInput.Mileage' Error:Field validation for 'Mileage' failed on the 'gte' tag",
    "error": "ข้อมูลไม่ถูกต้องหรือใส่ค่าไม่ครบถ้วน (ตัวเลขห้ามติดลบ และ ปีต้องสมเหตุสมผล)",
    "status": "error"
}
```
- statusCode --> 400 bad request


# Docker containers
- ### ฝั่ง Model Python
1. สร้าง Dockerfile ไว้ที่ folder TESA-Small-Project
2. requirements.txt ได้ทำการใส่ Library ตามนี้เพื่อให้ docker สามารถรันได้
```
fastapi==0.139.0
uvicorn==0.49.0
pydantic==2.13.4
pandas==3.0.3
joblib==1.5.3
scikit-learn==1.9.0
xgboost==3.3.0
```
3. สร้าง .dockerignore เพื่อป้องกันไฟล์ที่ไม่ต้องใช้ไม่ให้เข้า Docker Image
4. สั่ง train model python โดยใช้คำสั่ง
```
python train_model.py
```
#



- ### ฝั่ง Backend GO
1. สร้าง dockerfile ไว้ที่ root
2. สร้าง docker-compose.yml เพื่อเชื่อม Model กับ backend เข้าด้วยกัน โดยใช้ไฟล์ Dockerfile 
3. สร้างไฟล์ .dockerignore เพื่อกันไฟล์ที่ไม่ใช้เข้า Docker Image
4. สั่ง run Docker โดยใช้คำสั่ง
```
docker-compose up --build
```
# 

- ### การ Test API 
1. ไปที่ลิ้ง http://localhost:5000/docs
2. สั่งรันใน Terminal ด้วยคำสั่ง --> docker-compose up
3. ตรวจดู logs ใน terminal ถ้ามันขึ้นว่า ประเมินราคาสำเร็จแปลว่า model รับข้อมูลแล้ว train ออกมาได้
4. แต่ถ้าได้ statusCode 422 Unprocessable content แปลว่า ข้อมูลใน JSON มีตัวเลขติดลบหรือปีไม่ได้อยู่ใน 1900 เป็นต้นไป



