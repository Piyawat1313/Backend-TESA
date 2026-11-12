# 🚗 Smart Traffic Monitoring AI - Backend Integration Guide

โปรเจกต์นี้คือระบบ Edge AI (YOLOv8 + OpenCV) สำหรับตรวจจับและนับจำนวนยานพาหนะ/คน จากกล้องวงจรปิดแบบ Real-time โดยตัวระบบ Edge จะทำหน้าที่เป็น **MQTT Publisher** เพื่อส่งข้อมูลนับสถิติที่คัดกรองแล้วผ่านโปรโตคอล MQTT เพื่อให้ทีม Backend นำไปประมวลผลต่อ (Data Ingestion, Time-series Database, Dashboarding)

---

## 📡 1. MQTT Connection Specification (ข้อมูลการเชื่อมต่อ)

ในขั้นต้น ระบบได้ตั้งค่าการเชื่อมต่อเพื่อการทดสอบ (Staging/Dev environment) ไว้ดังนี้:

* **Protocol:** MQTT v3.1.1 / v5.0
* **Broker Host:** `test.mosquitto.org` *(หมายเหตุ: เมื่อขึ้น Production สามารถเปลี่ยนตัวแปรในโค้ดเพื่อชี้ไปยัง Internal Broker/AWS IoT Core ได้ทันที)*
* **Port:** `1883` (TCP/Unencrypted)
* **Target Topic:** `traffic/gate-1`
  * *Topic Pattern สำหรับ Production:* `traffic/{camera_id}` (เช่น `traffic/gate-2`, `traffic/intersection-a`)
* **Publish Rate (Throttling):** สั่งยิงข้อมูล **1 ครั้ง ทุกๆ 1 วินาที (1 Hz)** เพื่อไม่ให้ Payload ล้นเครือข่าย

---

## 📦 2. Payload Data Structure (รูปแบบข้อมูลที่ส่งไป)

ข้อมูลถูกส่งไปในรูปแบบ **JSON string (UTF-8)** ในทุกๆ 1 วินาที โดยเป็นยอดนับสะสมแบบ Real-time ณ วินาทีนั้นๆ (Snapshot count):

### ตัวอย่าง JSON Payload
```json
{
  "camera_id": "gate-1",
  "timestamp": "2026-07-05T14:48:41Z",
  "detections": {
    "car": 5,
    "motorcycle": 2,
    "person": 1
  }
}