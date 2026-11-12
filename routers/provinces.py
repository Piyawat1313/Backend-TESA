# ข้อ 2 รายชื่อจังหวัด
# ทำ GET /provinces ตอบรายชื่อจังหวัดที่มีไร่ โดยไม่ซ้ำกันและเรียงตามตัวอักษร
# คำใบ้: ใช้ set() แล้ว sorted()


from fastapi import APIRouter, HTTPException
from database import db, find_by_id


router = APIRouter(tags=["province"])

@router.get("/provinces")
def get_province():
    # ดึงเฉพาะชื่อจังหวัดออกมา วนทีละไร่แล้วหยิบ "province"
    provinces = [farm["province"] for farm in db["farms"]]

    # ตัดตัวซ้ำด้วย set() set เก็บค่าซ้ำไม่ได้ ใส่ซ้ำกี่ครั้งก็เหลือตัวเดียว:
    unique = set(provinces)

    # เรียงลำดับ
    result = sorted(unique)

    return result