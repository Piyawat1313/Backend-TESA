# 🏭 Smart Factory Safety Monitoring - AI Engine

ระบบ AI ตรวจจับความปลอดภัยในพื้นที่โรงงานอุตสาหกรรมแบบ Real-time ประมวลผลวิดีโอผ่านกล้อง CCTV เพื่อตรวจจับผู้ปฏิบัติงานที่ไม่สวมหมวกนิรภัย (`no-helmet`) และการบุกรุกเขตอันตราย (`Danger Zone Intrusion`) พร้อมส่งข้อมูลแจ้งเตือนไปยังระบบ Backend ผ่านโปรโตคอล MQTT

---

## 🌟 Key Features

* **Real-time Inference & Playback Synchronization:** ประมวลผลโมเดล ONNX (640x640) ด้วยสถาปัตยกรรม Decoupled Multithreading + Message Queue ควบคุมความเร็วการเล่นวิดีโอตรงตามนาฬิกาจริง (1X Speed Sync)
* **Danger Zone Intrusion Detection:** กำหนดพื้นที่ Polygon เขตอันตราย และคำนวณตำแหน่งพิกัดเท้า (Bottom-Center Reference Point) ของผู้ปฏิบัติงานเพื่อความแม่นยำด้วยตรรกะ `Point-in-Polygon`
* **Personal Protective Equipment (PPE) Check:** ตรวจจับการสวมใส่หมวกนิรภัย (`helmet` / `no-helmet`)
* **Lightweight IoT Data Payload:** สร้างและส่งโครงสร้างข้อมูล JSON ขนาดเล็ก พร้อมระบบ **3-Second Cooldown Logic** ป้องกันการส่งข้อมูลสแปมรัวตาม Frame Rate

---

## 🛠️ Requirements & Installation

### Prerequisites
* Python 3.8 หรือสูงกว่า
* ไฟล์โมเดล `best.onnx`
* ไฟล์วิดีโอทดสอบ `factory_cctv.mp4`

### Installation Steps

1. **Clone repository หรือเตรียมโฟลเดอร์โปรเจกต์**
2. **ติดตั้ง Libraries ที่จำเป็น:**
   ```bash
   pip install opencv-python numpy onnxruntime paho-mqtt

## Connection Details
MQTT Broker Host: broker.emqx.io

Port: 1883 (TCP)

Topic: factory/camera_01/alerts/high_priority

QoS Level: 1 (At least once delivery)

## ข้อมูลจะถูกส่งออกมาในรูปแบบ JSON (Lightweight Format):
```json
{
  "event_id": "8c5a91f2-1b32-4b8c-9a1d-72e81109a123",
  "camera_id": "CAM_01",
  "timestamp": 1721980000,
  "alert_type": "ZONE_INTRUSION",
  "object": {
    "class": "person",
    "confidence": 0.88,
    "bbox": [520, 200, 80, 150]
  }
}
```

## LINK คลิปวิดิโอทดสอบ
https://drive.google.com/drive/folders/1QTtmiOvDgMqtt_8XZ0i8MF38Iz19dAg0?usp=sharing
