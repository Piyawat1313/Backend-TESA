1. Project Setup & Architecture (เตรียมโครงสร้างระบบ)
- [X] Initialize Project: สร้างโปรเจกต์ด้วย Vite + React + TypeScript

- [X] Install Dependencies: ติดตั้ง Library ที่จำเป็น
```
UI/Styling: tailwindcss, lucide-react (สำหรับไอคอนสวยๆ)

HTTP Client: axios (สำหรับยิง API หา Go Backend)

Form Management: react-hook-form และ zod (สำหรับทำ Form Validation ฝั่ง Client)
```

- [X] Environment Variables: ตั้งค่าไฟล์ .env เพื่อเก็บ URL ของ Go Backend API (เช่น VITE_API_URL=http://localhost:8080/api/v1)

2. UI/UX Components Design (สร้างหน้าตาโปรแกรม)
ออกแบบหน้าจอให้กระชับ จบในหน้าเดียว (Single Page Application) เพื่อให้พนักงานป้อนข้อมูลได้รวดเร็ว

- [X] Layout Component: ทำ Navbar/Header แสดงชื่อระบบ "Smart Used Car Price Estimator" และส่วนท้ายของเว็บ (Footer)

- [X] Car Estimator Form Component: ฟอร์มรับข้อมูลสเปครถยนต์ตามที่ Backend กำหนด

```
Brand: ทำเป็น Dropdown (Select) เพื่อคุมไม่ให้พิมพ์ผิด (เช่น Toyota, Honda)

Year: ช่องกรอกปี ค.ศ. หรือทำเป็น Dropdown ย้อนหลังซัก 15-20 ปี

Mileage: ช่องกรอกตัวเลขเลขไมล์สะสม (กิโลเมตร)

Engine Size: ช่องกรอกขนาดเครื่องยนต์ (ซีซี) เช่น 1200, 1500, 1800
```


- [X] Result Display Component: การ์ดหรือโซนแสดงผลลัพธ์ราคากลางที่ประเมินได้

```
เน้นตัวเลขราคาให้ใหญ่ ชัดเจน (เช่น 485,000 บาท)

มีปุ่ม "ประเมินราคารถคันใหม่" เพื่อล้างค่า (Reset) ในฟอร์ม
```

- [X] Loading & Error State Components:
```
ทำ Animation รอโหลด (Spinner/Skeleton) ระหว่างที่รอ Python ประมวลผลราคา

ทำ Error Modal หรือ Alert Banner เผื่อในกรณีที่เซิร์ฟเวอร์ล่ม หรือกรอกข้อมูลผิดพลาด
```



3. Frontend Validation & Logic (ระบบตรวจสอบและเชื่อมต่อ API)
- [ ] Client-side Validation: ตรวจสอบข้อมูลก่อนส่งไป Backend (ช่วยลดภาระของ Server)
```
ห้ามมีช่องว่าง (Required)

เลขไมล์ (mileage) และขนาดเครื่องยนต์ (engine_size) ต้องเป็นตัวเลขที่มากกว่าหรือเท่ากับ 0

ปีจดทะเบียน (year) ต้องไม่มากกว่าปีปัจจุบัน (2026) และไม่เก่าจนเกินไป (เช่น ไม่ต่ำกว่าปี 2000)
```

- [ ] API Integration Service: เขียนฟังก์ชันสำหรับยิง Axios ไปที่ POST /api/v1/predict-price โดยส่ง Payload ตาม Format:

```
JSON
{
  "brand": "Toyota",
  "year": 2019,
  "mileage": 45000,
  "engine_size": 1800
}
```

- [ ] State Management: จัดการ State ภายในหน้าเว็บ
```
formData: เก็บค่าที่พนักงานกรอก

isLoading: เช็คสถานะว่ากำลังคำนวณราคาอยู่หรือไม่

result: เก็บค่าราคากลางที่ได้จาก Go Backend (estimated_price_thb)

error: เก็บข้อความแจ้งเตือนถ้า Backend พ่น Error 400 หรือ 500 กลับมา
```

4. Advanced & Polishing (เก็บรายละเอียดเพื่อความน่าใช้)
- [ ] Number Formatting: แปลงตัวเลขราคากลางและเลขไมล์ให้มีลูกน้ำคอมมาคั่นเพื่อให้พนักงานอ่านง่าย (เช่น จาก 485000 เป็น 485,000)

- [ ] Responsive Design: ใช้ Tailwind CSS ช่วยจัดการให้หน้าเว็บเปิดใช้งานบนแท็บเล็ตหรือมือถือได้ เผื่อพนักงานต้องเดินไปตรวจสภาพรถที่หน้างานแล้วกดประเมินราคาไปด้วย

- [ ] Mock Mode (Optional): ทำ Toggle สลับไปใช้ Mock Data ในฝั่ง Frontend เผื่อเอาไว้ทดสอบ UI ในช่วงที่เพื่อนฝั่ง Backend ยังทำ API หรือโมเดล AI ไม่เสร็จ




























