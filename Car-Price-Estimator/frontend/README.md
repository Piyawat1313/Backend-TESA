# Start Project frontend
1. ถ้าเรามีโฟลเดอร์อยู่แล้วให้ใช้คำสั่งนี้ในการเริ่มโปรเจค React
```
npm create vite@latest . -- --template react-ts
```
2. กรณีที่เราไม่ได้สร้างโฟลเดอร์ไว้ให้ใช้คำสั่งนี้
```
npm create vite@latest ชื่อ project --template react
```
3. Project ของหน้าบ้านจะใช้ React + Tailwindcss + Typescript


# วิธีการรันโปรเจค frontend
```
npm run dev
```

# Library frontend
1. ติดตั้ง Tailwind css postcss autoprefixer และทำการติดตั้ง @tailwindcss/vite เพื่อให้เราสามารถ import เข้ามาใน vite.config.ts โดยที่ไม่ต้องสร้างไฟล์ของ tailwind.config
```
npm install -D tailwindcss postcss autoprefixer
npm install tailwindcss @tailwindcss/vite
```

2. ติดตั้ง lucide-react มันคือ library icon
```
npm install lucide-react
```

3. ทำการติดตั้ง Axios เพื่อเป็นท่อส่งข้อมูลจากหน้าบ้านไปหาหลังบ้าน
```
npm install axios
```
4. ติดตั้งตัวจัดการฟอร์มและตัวเช็คความถูกต้องของข้อมูล From Management and Validation (React Hook From + Zod)
```
npm install react-hook-form @hookform/resolvers zod
```



