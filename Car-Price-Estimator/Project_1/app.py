import os
import logging
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
import pandas as pd
import joblib

# ตั้งค่า Logging ไว้ดูว่าเพื่อนส่ง Request อะไรเข้ามาบ้าง
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Smart Used Car Estimator - ML Engine",
    description="Python Micro-API for AI/ML Engine prediction service",
    version="1.0.0"
)

# 1. โหลดไฟล์โมเดลขึ้นมาเตรียมไว้บน RAM ตั้งแต่ตอนเปิดเซิร์ฟเวอร์
MODEL_PATH = os.path.join("models", "car_price_model.joblib")
try:
    model = joblib.load(MODEL_PATH)
    logger.info(f"✅ โหลดโมเดลสมอง AI สำเร็จจาก {MODEL_PATH}")
except Exception as e:
    logger.critical(f"❌ ไม่สามารถโหลดโมเดลได้: {str(e)}")
    raise RuntimeError(f"ไม่พบไฟล์โมเดลที่ {MODEL_PATH} กรุณารัน train_model.py ก่อน")

# 2. สร้าง Data Validation ด้วย Pydantic เพื่อตรวจจับความผิดพลาดก่อนเข้าโมเดล
class CarSpec(BaseModel):
    brand: str = Field(..., description="ยี่ห้อรถยนต์ (Make)", min_length=1, example="Toyota")
    model_name: str = Field(..., description="รุ่นย่อย (Model)", min_length=1, example="Camry")
    year: int = Field(..., description="ปี ค.ศ. ที่จดทะเบียน", ge=1900, le=2026, example=2019)
    mileage: float = Field(..., description="เลขไมล์สะสม (กิโลเมตร) ต้องไม่ติดลบ", ge=0.0, example=45000.0)
    engine_size: float = Field(..., description="ขนาดเครื่องยนต์ ซีซี ต้องไม่ติดลบ", ge=0.0, example=1800.0)
    fuel_type: str = Field(..., description="ประเภทน้ำมัน", min_length=1, example="Petrol")
    transmission: str = Field(..., description="ระบบเกียร์", min_length=1, example="Automatic")

# 3. สร้าง Endpoint POST /predict เพื่อรับค่าจาก Go Backend ของเพื่อน
@app.post("/predict", status_code=status.HTTP_200_OK)
async def predict_price(car: CarSpec):
    logger.info(f"📥 ได้รับคำขอประเมินราคา: {car.brand} {car.model_name} ปี {car.year}")
    
    try:
        # คำนวณอายุรถจากปีปัจจุบัน (2026) เพื่อให้ตรงกับฟอร์แมตตอนเรา Train โมเดล
        CURRENT_YEAR = 2026
        car_age = CURRENT_YEAR - car.year
        
        # แปลงข้อมูล JSON จาก Go ให้เป็น DataFrame 1 แถวที่สะกดตรงกับตอนเทรนเป๊ะๆ
        input_data = pd.DataFrame([{
            'Brand': car.brand,
            'Model': car.model_name,
            'Fuel_Type': car.fuel_type,
            'Transmission': car.transmission,
            'Car_Age': car_age,
            'Mileage': car.mileage,
            'Engine_Size': car.engine_size
        }])
        
        # ส่งข้อมูลให้โมเดล XGBoost คำนวณราคากลาง
        predicted_price = model.predict(input_data)[0]
        
        # ป้องกันค่าติดลบ และปัดเศษทศนิยม 2 ตำแหน่ง
        final_price = max(0.0, round(float(predicted_price), 2))
        
        logger.info(f"📤 ประเมินราคาสำเร็จ: {final_price:,.2f} บาท")
        
        # คืนค่ากลับไปให้ Go Backend
        return {
            "estimated_price": final_price
        }
        
    except Exception as e:
        logger.error(f"❌ เกิดข้อผิดพลาดระหว่างคำนวณราคา: {str(e)}")
        raise HTTPException(status_code=500, detail="เกิดข้อผิดพลาดภายในโมเดล AI/ML")