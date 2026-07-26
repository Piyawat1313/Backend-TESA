## Frontend TODO List: Smart Traffic Dashboard
1. การตั้งค่าโครงสร้างโปรเจค (Project Setup & Architecture)

- [X] REQ-FE-01: Initialize Project

```
ตั้งค่าโปรเจคด้วย Vite + React + TypeScript

ติดตั้งและคอนฟิก Tailwind CSS สำหรับทำ UI Styling

ติดตั้ง Lucide React (หรือ Icon Library อื่นๆ) สำหรับสัญลักษณ์กล้อง, ยานพาหนะ, และการแจ้งเตือน
```
- [X] REQ-FE-02: Real-time Connection Setup (Websocket/SSE)
```
เนื่องจาก Go Backend รับข้อมูลจาก MQTT เพื่อความปลอดภัยและความง่ายของ Frontend ควรให้ Go Backend พ่นข้อมูลต่อผ่าน WebSocket หรือ Server-Sent Events (SSE)

เขียน Custom Hook ใน React (เช่น useTrafficWebSocket.ts) เพื่อจัดการ Connection, Reconnect อัตโนมัติเมื่อหลุด, และเก็บข้อมูลลง State
```

2. การพัฒนาหน้าจอแสดงผล (Dashboard UI Components)
- [X] REQ-FE-03: Live Status Overview Cards (สรุปจำนวนภาพรวม)

```
ทำการ์ดแสดงจำนวนรถยนต์ (Car Counter) และรถจักรยานยนต์ (Motorcycle Counter) ที่อยู่ในเฟรมปัจจุบัน

ทำการ์ดแสดงจำนวนคน (Person Counter) เพื่อเฝ้าระวังความปลอดภัย

แสดงเวลาอัปเดตล่าสุด (timestamp จาก JSON)
```

- [X] REQ-FE-04: Video Stream / Camera Placeholder Grid

```
ทำ Layout รองรับการดูกล้อง (เช่น แบ่งเป็น Grid รองรับ gate-1, gate-2 ในอนาคต)

Option สำหรับเฟสถัดไป: เตรียมพื้นที่สำหรับเปิด Stream ภาพ (WebRTC หรือ MJPEG จาก Python) แต่ในเฟสแรกให้ทำเป็น Mockup กล้อง CCTV สวยๆ คู่กับข้อมูล Real-time เลขนับก่อน
```

3. ระบบแจ้งเตือนอัจฉริยะและความหนาแน่น (Alert & Capacity Management)

- [X] REQ-FE-05: Real-time Alert Notification (Toast/Banner)

```
สร้าง Component สำหรับการแจ้งเตือนฉุกเฉิน (Alert)

เมื่อรับ Data ที่มี car > 5 (ตาม Logic ของ Backend) ให้แสดง Pop-up หรือ Banner สีแดงกระพริบตัวหนา: "[ALERT] Traffic Jam Detected at Gate-1!" พร้อมเสียงแจ้งเตือน (ถ้ามี)
```

- [X] REQ-FE-06: Occupancy Visualizer (เกจวัดความหนาแน่น)

```
นำจำนวนรถที่นับได้ไปคำนวณเทียบกับความจุสูงสุดของลานจอดรถ (เช่น สมมติโควตาประตูนี้รับได้ 10 คัน)

แสดงผลเป็น Progress Bar หรือตัวเลข % (เช่น 80% Full) โดยเปลี่ยนสีตามความหนาแน่น (เขียว 🟢 -> เหลือง 🟡 -> แดง 🔴)
```

4. การเก็บประวัติและการแสดงกราฟ (Historical Data & Charts)

- [X] REQ-FE-07: Real-time Line Chart (กราฟแนวโน้ม)

```
ติดตั้ง Library กราฟ เช่น recharts หรือ chart.js

นำข้อมูล detections ที่วิ่งเข้ามาทุกๆ 1-2 วินาที มาพล็อตเป็นกราฟเส้น (Line Chart) แสดงการขึ้น-ลงของจำนวนรถยนต์และจักรยานยนต์แบบ Real-time (เห็น Trend ความหนาแน่นย้อนหลัง 1-5 นาที)
```

5. การทดสอบและการรับมือกรณีระบบล่ม (Integration & Error Handling)

- [X] REQ-FE-08: Connection Status Indicator

```
ทำไฟสถานะมุมจอเพื่อบอกว่า Frontend เชื่อมต่อกับ Backend สำเร็จหรือไม่ (🟢 Connected / 🔴 Disconnected)
```

- [X] REQ-FE-09: Graceful Reconnection & Skeleton Loaders

```
หาก Go Backend ปิดตัวลง หน้าจอฝั่ง Frontend ต้องไม่ค้างหรือ Crash แต่ต้องขึ้นสถานะกำลังพยายามเชื่อมต่อใหม่ (Reconnecting...)

แสดง Skeleton Screen ระหว่างรอ Data เฟรมแรกจากระบบ AI
```
## ตัวอย่าง Mock State (JSON) ที่ Frontend ต้องเตรียมรับมือ:

```TypeScript
interface TrafficData {
  camera_id: string;
  timestamp: string;
  detections: {
    car: number;
    motorcycle: number;
    person: number;
  };
  is_congested: boolean; // Backend ช่วยประเมินและแนบ flag Alert มาให้
}
```