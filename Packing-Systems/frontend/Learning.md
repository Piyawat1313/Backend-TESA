# Frontend TODO List: Smart Gate & Security Dashboard

1. โครงสร้างระบบและการเชื่อมต่อข้อมูลขั้นสูง (Architecture & Advanced Integration)
- [ ] REQ-FE-01: Dockerize Frontend Application
```
เขียน Dockerfile สำหรับ Frontend (แนะนำ Multi-stage build ใช้ Node.js สำหรับ build และ Nginx สำหรับ serve static files เพื่อให้ Image เล็กและเบา)

นำบริการ Frontend เข้าไปผูกในไฟล์ docker-compose.yml ร่วมกับเพื่อน (เป็น Service ที่ 4) เพื่อให้กด docker compose up ทีเดียวแล้วหน้าเว็บรันขึ้นมาพร้อมระบบหลังบ้านทันที
```

- [ ] REQ-FE-02: Environment Variable Configuration
```
ตั้งค่าให้ Endpoint ของ WebSocket / API ดึงค่าจาก .env (เช่น VITE_API_URL) เพื่อให้เปลี่ยน IP ของ Server ปลายทางได้ง่ายเมื่อนำไป Deploy บน Docker Environment ที่ต่างกัน
```

2. ระบบแสดงภาพและพิกัดป้ายทะเบียนเรียลไทม์ (Dynamic Bounding Box Overlay)

- [ ] REQ-FE-03: Video Canvas with Bounding Box Overlay
```
พัฒนา Component ที่นำพิกัดป้ายทะเบียน (x_min, y_min, x_max, y_max หรือ bbox) และ confidence ที่ AI ส่งมา มาวาดเป็นกรอบสี่เหลี่ยมสีเขียว/แดง ทับลงบนหน้าจอวิดีโอจำลองแบบ Dynamic โดยใช้ CSS Absolute Positioning หรือ HTML5 Canvas
```

- [ ] REQ-FE-04: AI Performance Telemetry

```
ดึงค่า Latency หรือ FPS (ถ้ามีส่งมา) มาแสดงผลเพื่อโชว์ความแรงของ ONNX Runtime Engine ให้ผู้ใช้งานเห็นว่าระบบประมวลผลได้เร็วขนาดไหน
```

3. ระบบบันทึกประวัติและตรวจสอบย้อนหลัง (Historical Logs & Gate Management)
- [ ] REQ-FE-05: Real-time Gate Log Table (ตารางประวัติเข้า-ออก)
```
สร้างตารางแสดงประวัติการเปิด-ปิดประตูและการตรวจจับป้ายทะเบียน (ดึงข้อมูลเรียลไทม์ + ดึงข้อมูลย้อนหลังที่ Go บันทึกลง PostgreSQL/SQLite)

มีระบบคัดกรอง (Filter) ตามระดับความมั่นใจ (Confidence Score), ค้นหาป้ายทะเบียน หรือตัวกรองช่วงเวลา (Timestamp)
```

- [ ] REQ-FE-06: Snapshot & Detail Modal

```
เมื่อคลิกที่แถวประวัติ ให้มี Modal ป๊อปอัปแสดงรายละเอียด เช่น รูปภาพจำลองบริเวณป้ายทะเบียนที่ถูกครอป, ค่าความมั่นใจ, และสถานะการอนุญาตให้ผ่าน (Allowed / Denied)
```

4. หน้าจอควบคุมและมอนิเตอร์ระบบ (DevOps & Infrastructure Status หน้าบ้าน)

- [ ] REQ-FE-07: Docker Container Health Dashboard
```
ทำ UI ส่วนเล็กๆ เพื่อมอนิเตอร์สถานะระบบ (Health Check) ของ Container ทั้ง 4 ตัว (ai-engine, backend-api, mqtt-broker, frontend) ว่ารันอยู่ (Up) หรือดับไป (Down) โดยดึงข้อมูลสถานะนี้มาจาก Go Backend
```

- [ ] REQ-FE-08: Manual Gate Override Toggle

```
ทำปุ่มกดจำลองสำหรับผู้ดูแลระบบ (Admin Interface) ในการสั่งเปิด-ปิดไม้กั้นประตู (Gate Control) ด้วยตัวเอง ในกรณีที่ AI ตรวจสอบป้ายทะเบียนไม่ผ่าน (ส่ง Request ไปยัง Go Backend)
```
### ตัวอย่าง Interface (TypeScript) ที่ฝั่ง Frontend ต้องออกแบบมารองรับ:
```TypeScript
interface LicensePlateLog {
  id: string;
  camera_id: string;
  timestamp: string;
  detected_value: string; // เช่น "กข 1234 กรุงเทพฯ" หรือ "VIP_STICKER"
  confidence: number;     // ค่าความมั่นใจจาก ONNX เช่น 0.95
  bbox: {                 // พิกัดสำหรับวาดกรอบบนหน้าจอ
    x: number;
    y: number;
    width: number;
    height: number;
  };
  status: 'ALLOWED' | 'SUSPICIOUS' | 'UNKNOWN';
}
```