# ข้อ 1 นับจำนวน
# ทำ GET /beans/count ตอบจำนวนเมล็ดกาแฟทั้งหมด
# ผลลัพธ์: {"total": 40}
# คำใบ้: ต้องประกาศ route นี้ ก่อน /beans/{bean_id} ไม่งั้น FastAPI จะคิดว่า count คือ id ลองสลับลำดับดูว่าเกิดอะไรขึ้น

from fastapi import APIRouter, HTTPException
from database import db, find_by_id

router = APIRouter(prefix="/beans", tags=["Beans"])

# ต้องอยู่ก่อน /{bean_id}
@router.get("/count")
def count_beans():
    return {"total": len(db["beans"])}

@router.get("/{bean_id}")
def get_bean(bean_id: str):
    bean = find_by_id("beans", bean_id)

    if not bean:
        raise HTTPException(404, f"ไม่พบเมล็ดกาแฟ {bean_id}") 

    return {"total": len(db["beans"])}
