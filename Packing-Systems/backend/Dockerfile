# Build stage
FROM golang:1.26-alpine AS builder

# ติดตั้ง tool ที่จำเป็น gcc, musl-dev สำหรับ CGO ถ้าใช้ SQLite
RUN apk add --no-cache gcc musl-dev

# กำหนด Working Directory ภายใน Container
WORKDIR /app

# คัดลอกไฟล์ go.mod และ go.sum เพื่อทำการดาวน์โหลด Dependencies ก่อน  ตัวช่วยทำ Caching
COPY go.mod go.sum ./
RUN go mod download

# คัดลอกโค้ดทั้งหมดในโปรเจคเข้ามา
COPY . .

# คอมไพล์โปรเจกต์ Go ให้เป็นไฟล์ Binary ชื่อ "main"
# CGO_ENABLED=1 จำเป็นต้องเปิดถ้าใช้ SQLite (เพราะ SQLite พึ่งพา library ภาษา C)
ENV CGO_ENABLED=1
RUN GOOS=linux go build -o main .

# Final run stage 
FROM alpine:3.19

# ติดตั้ง ca-certificates (เผื่อมีการเรียกใช้ HTTPS API) และ tzdata (สำหรับตั้งค่าเวลา)
RUN apk add --no-cache ca-certificates tzdata
ENV TZ=Asia/Bangkok

WORKDIR  /app

# คัดลอกเฉพาะไฟล์ Binaryที่คอมไพล์เสร็จแล้วจาก Stage 1 (builder) มาใช้งาน
COPY --from=builder /app/main .

# เปิด Port ตามที่ Gin Web Framework
EXPOSE 8080

# สั่งให้ทำงานเมื่อ Container เริ่มเปิดใช้งาน
CMD ["./main"]