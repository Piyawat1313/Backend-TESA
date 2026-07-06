# start Project
```
go mod init Traffic-System
```
- คำสั่งเริ่มต้นในการเขียนภาษา Go สร้างระบบจัดการ Library

```
go get github.com/gin-gonic/gin
```
- การโหลดเครื่องมือสำเร็จรูปมาใช้ เราได้ทำการดาวโหลด Gin ที่เป็น framework ช่วยสร้าง Web API

```
go get github.com/eclipse/paho.mqtt.golang
```
- โหลดไลบารี่ mqtt มาใช้ในโปรเจค

# วิธีการรันภาษา GO
1. go run main.go --> สำหรับโค้ดที่รวมทุกอย่างเอาไว้ใน main
2. go run . --> รันทั้งหมดที่อยู่ในโฟลเดอร์


# Dockerfile ฝั่ง Backend
```
Dockerfile --> ทำหน้าที่เป็นพิมเขียว เป็นสูตรที่คอยบอก Docker ว่า ช่วยสร้างสภาพแวดล้อมจำลองให้หน่อย

FROM golang:1.26-alpine AS builder --> ดึง image พื้นฐานที่ติดตั้งภาษา Go โดยใช้ version 1.26 ใช้ระบบปฏิบัติการ alpine Linux

AS builder --> เป็นการตั้งชื่อเล่นให้กับ Image ว่า builder เพื่อให้เราสามารถหยิบไปใช้ได้

WORKDIR /app --> สั่งให้สร้างโฟลเดอร์ชื่อ app และย้ายการทำงานไปอยู่ในโฟลเดอร์นี้

COPY go.mod go.sum ./ --> ก็อบปี้ไฟล์โดยระบุ Library ชื่อ go.mod go.sum

RUN go mod download --> สั่งให้ GO ดาวโหลดไลบารี่หรือ modules ภายนอกทั้งหมด

COPY . . --> ก็อบปี้โค้ดที่เหลือทั้งหมด เข้าไปในตู้ระบบจำลอง

RUN CGO_ENABLED=0 GOOS=linux go build -o main . --> สั่ง compile code ทั้งหมดออกมาเป็นไฟล์ Executable Binary ไฟล์รันโปรแกรม ตัวเดี่ยวๆ ชื่อว่า main

CGO_ENABLED=0 --> สั่งปิดการเชื่อมต่อไลบรารี่ภาษา C เพื่อให้ไฟล์ที่ได้สามารถรันเดี่ยวๆ ได้ทุกที่โดยไม่ต้องพึ่งระบบปฏิบัติการ

GOOS=linux --> บังคับให้คอมไพล์ให้ปลายทางเป็นระบบปฏิบัติการ LINUX

FROM alpine:latest --> เคลียร์ตู้ใหม่ โดยเปิดตู้ LINUX Alpine ตัวเปล่าๆ ล่าสุดขึ้นมา

RUN apk --no-cache add ca-certificates --> สั่งติดตั้งใบรับรองความปลอดภัยทาง Internet

WORKDIR /root/ --> สั่งย้ายตำแหน่งไปทำงานในโฟลเดอร์ root ในตู้ใหม่

COPY --from=builder /app/main . --> การสั่งข้ามไปดึงไฟล์โปรแกรมที่ชื่อ main ที่ compile เสร็จจากตู้ builder เอาเข้ามาวางในตู้ปัจจุบัน

CMD ["./main"] --> ถ้าตู้ใหม่ถูกใช้งาน ให้ทำการรันไฟล์ main ขึ้นมาทันทีตลอดอายุขัย
```

# Docker-compose
```
services --> เป็นการบอกรายชื่อของู้ container ทั้งหมด เป็น key หลักของ Docker compose

mqtt-broker --> ชื่อเรียกของตู้ระบบปฏิบัติการภายในระบบ Docker compose

image: eclipse-mosquitto:latest --> สั่งให้ docker ไปดาวน์โหลดตัวโปรแกรมสำเร็จรูป ที่ชื่อ eclipse-mosquitto:latest รุ่นล่าสุดจากคลังออนไลน์

container_name --> ชื่อตู้ container สำหรับตัวนี้

ports --> เป็นการแชร์พอตเน็ตเวิร์ก ระหว่างโลกภายนอกกับภายในตู้คอนเทรนเนอร์

volumes --> การเจาะหน้าต่างเชื่อมต่อโฟลเดอร์ระหว่างเครื่องเรากับข้างในตู้ container

restart --> กลไกความทนทานของระบบ

depends_on --> ตัวกำหนดลำดับก่อนหลัง สั่งให้ docker ห้ามเปิดตู้สุ่มสี่สุ่มห้า ถ้ายังไม่มีตัวกลางอย่าง mqtt-broker

```

# Test Systems
1. run backend ด้วยคำสั่ง docker-compose up --build || docker-compose up
2. เข้าไปหาตัว model ซึ่งอยู่โปรเจค 2 ใช้คำสั่ง cd Project_2 
3. จากนั้น run model python ด้วยคำสั่ง python ai_stream.py
4. ผลจาก model จะแสดงผลการ detect พร้อมระบุว่ารถที่เจอมีกี่คัน
5. ส่วนฝั่ง backend จะได้ log แบบนี้ [ALERT] Traffic Jam Detected at ! (Cars: 30, Motorcycle: 0) ในกรณีที่รถมากกว่า 5 คัน