# 1. เลือก Base Image เป็น Python 3.10 เวอร์ชัน slim (ขนาดเล็ก เบา โหลดเร็ว)
FROM python:3.10-slim

# 2. กำหนดโฟลเดอร์ทำงานภายใน Container (เหมือนการสร้างโฟลเดอร์ชื่อ app แล้ว cd เข้าไป)
WORKDIR /app

# 3. ก๊อปปี้ไฟล์ requirements.txt จากเครื่องเรา เข้าไปใน Container
COPY requirements.txt .

# 4. สั่งติดตั้ง Library ต่างๆ ตามที่ระบุไว้
# (ใช้ --no-cache-dir เพื่อไม่ให้ Docker เก็บไฟล์ขยะจากการติดตั้งไว้ ช่วยให้ Image เล็กที่สุด)
RUN pip install --no-cache-dir -r requirements.txt

# 5. ก๊อปปี้ไฟล์ที่เหลือทั้งหมดในโฟลเดอร์ (main.py, license_plate.onnx, test.jpg) เข้าไปใน Container
COPY . .

# 6. คำสั่งสุดท้ายที่จะรันอัตโนมัติเมื่อ Container ถูกเปิดขึ้นมา
CMD ["python", "main.py"]