## start project 
```
go mod init Packing-Systems
```

## Download Library 
```
go get github.com/gin-gonic/gin --> frame work ของ GO ช่วยสร้าง Web API

go get gorm.io/gorm --> ดาวน์โหลด Gorm เพื่อเอาไว้แปลงวัตถุที่เป็น struct ไปเป็นคำสั่ง SQL และคุยกับ database โดยอัตโนมัติ สามารถสร้าง Table ให้อัตโนมัติ

go get gorm.io/driver/sqlite --> ดาวน์โหลดปลั๊กอินภาษาเสมือน database driver สำหรับตู้ SQLite
```

## อธิบาย mossquitto.conf 
- mossquitto.conf --> เอาไว้ตั้งค่าการทำงานของ Eclipse Mosquitto ทำหน้าที่เป็น MQTT Broker (ตัวกลางในการรับ-ส่งข้อมูล) 

## หน้าที่ของ file mossquitto.conf
- เป็นตัวข้อกำหนดของการทำงานในโปรเจค
1. listner 1883 --> สั่งให้เปิดพอต 1883 ในการเชื่อมต่อ ใช้พอตนี้ในการสื่อสารกันระหว่าง model กับ backend

2. allow_anonymous true --> อนุญาตให้ภายนอกเข้ามาส่งข้อมูลหรืออ่านข้อมูลได้เลย โดยที่ไม่ต้อง login


## วิธีการ Testing 
1. เมื่อสร้าง dockerfile เอาไว้ทั้งสองระบบแล้ว ให้ทำการสร้าง docker-compose.yml ไว้ที่ root 

2. พอทำการสร้าง docker-compose.yml เสร็จแล้วให้ทำการรัน docker โดยใช้คำสั่ง docker-compose up --build

3. พอรัน docker เสร็จ ผลที่ได้จะเป็นแบบนี้
```
[+] up 4/4
 ✔ Image packing-systems-go-backend Built               1.9s
 ✔ Image packing-systems-ai-model   Built               1.9s
 ✔ Container go-backend             Recreated           0.1s
 ✔ Container ai-model               Recreated           0.1s
Attaching to ai-model, go-backend, mqtt-broker
mqtt-broker  | 1783699942: Error: Unable to open config file /mosquitto/config/mosquitto.conf.
mqtt-broker exited with code 3
go-backend   | Database migrated successfuly!
ai-model     | /app/main.py:17: DeprecationWarning: Callback API version 1 is deprecated, update to latest version
ai-model     |   client = mqtt.Client()
go-backend   | 2026/07/10 23:12:26 MQTT Connection Error: network Error : dial tcp: lookup mqtt-broker on 127.0.0.11:53: no such host
go-backend exited with code 1
ai-model     | MQTT Connection warning: [Errno -2] Name or service not known (Testing locally?)
ai-model     | Loading ONNX model...
ai-model     | Running inference...
ai-model     | Detected License Plate! Bounding Box: [421, 886, 388, 181], Confidence: 0.83
ai-model     | Saved cropped image as 'cropped_plate_result.jpg'
```

4. เมื่อต้องการเทสและดูว่าผลลัพธิ์ตรงกับเพื่อนหรือไม่ ให้ดาวน์โหลดรูป มา 1 รูป ที่เป็น รถ + ป้ายทะเบียนชัดเจน
!["ทะเบียนรถ"](./Project_3/test.jpg)

5. พอเราเทสเสร็จ ผลลัพธิ์ที่จะได้ต้องเป็นแบบนี้ 
```json
{
    "detected": "license_plate", 
    "confidence": 0.83, 
    "bbox": [421, 886, 388, 181]
}
```
