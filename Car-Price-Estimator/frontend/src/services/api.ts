import axios from 'axios';
import {z} from 'zod';



// กำหนดกฎเหล็กสำหรับตรวจสอบข้อมูลด้วย Zod
export const carFormSchema = z.object({
    brand: z.string().min(1, "กรุณาเลือกยี่ห้อรถยนต์"),

    model_name: z.string().min(1, "กรุณากรอกรุ่นรถยนต์ด้วย"),

    year: z.coerce
        .number()
        .min(1900, "ระบบไม่รองรับรถยนต์ที่ตำกว่าปี 1900")
        .max(2026, "ปีจดทะเบียนห้ามเกินปีปัจจุบัน"),

    mileage: z.coerce
        .number()
        .min(0, "เลขไมล์ต้องมีค่ามากกว่าหรือเท่ากับ 0"),
    
    engine_size: z.coerce
        .number()
        .min(0, "ขนาดของเครื่องยนต์ต้องมีค่ามากกว่าหรือเท่ากับ 0"),
    
    fuel_type: z.string().min(1, "กรุณาเลือกประเภทน้ำมัน"),

    transmission: z.string().min(1, "กรุณาเลือกเกียร์รถยนต์")
});

// ดึง type จาก zod Schema เพื่อเอาไปใช้ในฟอร์ม React
export type CarFormData = z.infer<typeof carFormSchema>;

// ดึงค่าท่อส่งข้อมูลจาก .env
const API_URL = import.meta.env.VITE_API_URL;

export const predictCarPrice = async (carData: any) => {
    try{
        // ส่งผลไปที่ path http://localhost:8080/api/v1/predict-price
        const response = await axios.post(`${API_URL}/predict-price`, carData);
        
        return response.data;
    }catch(error){
        console.error("Error predicting price: ", error);
        throw error;
    }
}