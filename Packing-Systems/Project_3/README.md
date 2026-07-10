# Smart Automated Gate - AI/ML Inference Service

โฟลเดอร์นี้บรรจุซอร์สโค้ดฝั่ง AI/ML Developer สำหรับระบบตรวจสอบและคัดแยกป้ายทะเบียนรถอัตโนมัติ โดยใช้ **ONNX Runtime** และ **OpenCV** ในการรัน Inference (ไม่พึ่งพา Ultralytics/PyTorch บน Production เพื่อความเบาและ High FPS) และทำการส่งผลลัพธ์ผ่าน **MQTT Publisher**

## 📂 โครงสร้างไฟล์ที่ส่งมอบ
* `main.py` -> สคริปต์หลักในการทำ Pre-processing, Inference (ONNX), Post-processing (NMS/Crop) และ MQTT Publish
* `license_plate.onnx` -> ไฟล์โมเดลที่ผ่านการ Custom Train (YOLOv8n) และ Export เป็นฟอร์แมต ONNX เรียบร้อยแล้ว
* `requirements.txt` -> รายชื่อ Dependencies ที่จำเป็น (ใช้เวอร์ชัน headless สำหรับ Docker environment)
* `Dockerfile` -> ไฟล์คอนฟิกสำหรับสร้าง Docker Image ของบริการนี้ (Python 3.10-slim)

---

## 🛠️ ข้อมูลสำหรับฝั่ง Backend / DevOps (เพื่อนำไปรวมระบบ)

### 1. การตั้งค่าเครือข่ายภายใน (MQTT Connection)
* ในโค้ด `main.py` ได้ตั้งค่าตัวแปร `MQTT_BROKER = "mqtt-broker"` ไว้เป็นค่าเริ่มต้นตามสเปกของระบบ
* **รบกวนฝั่ง Backend:** ตั้งชื่อ Service ของ MQTT Broker (Mosquitto) ในไฟล์ `docker-compose.yml` ให้ชื่อตรงกับ `mqtt-broker` เพื่อให้ Network ภายในของ Docker สามารถค้นหากันเจอโดยตรง

### 2. โครงสร้างข้อมูลที่ส่งออก (MQTT Payload)
เมื่อ AI ตรวจพบป้ายทะเบียนรถ จะทำการ Publish ข้อมูลไปยัง:
* **Topic:** `gate/inspection/plate`
* **Format:** JSON Payload
* **ตัวอย่าง Data:**
```json
{
  "detected": "license_plate",
  "confidence": 0.92,
  "bbox": [145, 230, 400, 110]
}
