# ใช้ Python 3.10 slim เพื่อความกะทัดรัด (Lightweight)
FROM python:3.10-slim

# กำหนดโฟลเดอร์ทำงานภายใน Container
WORKDIR /app

# ติดตั้ง System Dependencies ที่จำเป็นสำหรับ OpenCV และ ONNXRuntime
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# คัดลอกไฟล์ requirements และติดตั้ง Library
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# คัดลอกโค้ดทั้งหมด (main.py, best.onnx, วิดีโอ) เข้าไปใน Container
COPY . .

# คำสั่งรันโปรแกรมเมื่อ Container บูต
CMD ["python", "main.py"]