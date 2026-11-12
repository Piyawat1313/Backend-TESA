import json 
from pathlib import Path
from typing import Optional, Literal

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from routers import beans, provinces, grade, farms



# Schema ด้วย Pydantic (ตรวจสอบข้อมูลที่ client ส่งมา)
class BeanCreate(BaseModel):
    name: str
    grade_id: str
    farm_id: str
    process: Literal["Natural", "Washed", "Honey", "Semi-washed"]
    screen_size: int = Field(ge=10, le=20)
    moisture_percent: float = Field(ge=0, le=20)
    defect_percent: float = Field(ge=0, le=100)
    cupping_score: float = Field(ge=0, le=100)
    flavor_notes: list[str] = []
    harvest_year: int
    price_thb_per_kg: float = Field(gt=0)
    stock_kg: float = Field(ge=0)

class BeanUpdate(BaseModel):
    # ทุกฟิลด์เป็น Optional เพราะ PATCH แก้แค่บางส่วน
    name: Optional[str] = None
    price_thb_per_kg: Optional[float] = Field(default=None, gt=0)
    stock_kg: Optional[float] = Field(default=None, ge=0)
    flavor_notes: Optional[list[str]] = None


# ============= สร้าง app =============

app = FastAPI(title = "Robusta Coffee API", version = "1.0")

app.include_router(beans.router)
app.include_router(provinces.router)

# === root ===
@app.get("/")
def root():
    return {"message": "Robusta Coffee API", "docs": "/docs"}

#  ==== grade ========= 
app.include_router(grade.router)

# =========== FARMS ============= 
app.include_router(farms.router)


# =========== BEANS (CRUD ครบ) =================
SortField = Literal["price_thb_per_kg", "cupping_score", "stock_kg", "harvest_year", "name"]


@app.get("/beans")
def list_beans(
    grade_id: Optional[str] = None,
    process: Optional[str] = None,
    available: Optional[bool] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    q: Optional[str] = Query(None, description="ค้นหาในชื่อและ flavor notes"),
    sort: SortField = "name",
    order: Literal["asc", "desc"] = "asc",
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    result = db["beans"]

    # ========== filter ============
    if grade_id:
        result = [b for b in result if b["gread_id"] == grade_id]

    if process:
        result = [b for b in result if b["process"] == process]

    if available:
        result = [b for b in result if b["available"] == available]

    if min_price is not None:
        result = [b for b in result if b["price_thb_per_kg"] >= min_price]

    if max_price is not None:
        result = [b for b in result if b["price_thb_per_kg"] <= max_price]

    if q:
        result = [b for b in result
                  if q in b["name"] or any(q in note for note in b["flavor_notes"])]

    # ============== sort ===================
    result = sorted(result, key=lambda b: b[sort], reverse=(order == "desc"))

    # ========= แบ่งหน้า ==============
    total = len(result)
    start = (page - 1) * limit
    return  {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit,
        "data": result[start: start + limit], 
    }

@app.get("/beans/{bean_id}")
def get_bean(bean_id: str, expand: bool = False):
    bean = find_by_id("beans", bean_id)
    if not bean:
        raise HTTPException(404, f"ไม่พบเมล็ดกาแฟ {bean_id}")

    if expand:  # แนบข้อมูลเกรดและไร่
        return {**bean,
                "grade": find_by_id("grades", bean["grade_id"]),
                "farm": find_by_id("farms", bean["farm_id"])}
    return bean

@app.post("/beans", status_code=status.HTTP_201_CREATED)
def create_bean(payload: BeanCreate):
    if not find_by_id("grades", payload.grade_id):
        raise HTTPException(400, f"grade_id '{payload.grade_id}' ไม่มีอยู่จริง")

    if not find_by_id("farms", payload.farm_id):
        raise HTTPException(400, f"farm_id '{payload.farm_id}' ไม่มีอยู่จริง")

    next_num = max(int (b["id"][2:]) for b in db["beans"]) + 1

    new_bean = {
        "id": f"RB{next_num:03d}",
        "sku": f"ROB-{payload.grade_id}-{next_num:03d}",
        **payload.model_dump(),
        "available": payload.stock_kg > 0,
    }

    db["beans"].append(new_bean)
    save_db()
    return new_bean

@app.patch("/beans/{bean_id}")
def update_bean(bean_id: str, payload: BeanUpdate):
    bean = find_by_id("beans", bean_id)

    if not bean:
        raise HTTPException(404, f"ไม่พบเมล็ดกาแฟ {bean_id}")

    changes = payload.model_dump(exclude_unset=True)  # เอาเฉพาะฟิลด์ที่ส่งมา
    bean.update(changes)
    bean["available"] = bean["stock_kg"] > 0
    save_db()
    return bean

@app.delete("/beans/{bean_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bean(bean_id: str):
    bean = find_by_id("beans", bean_id)

    if not bean:
        raise HTTPException(404, f"ไม่พบเมล็ดกาแฟ {bean_id}")
    db["beans"].remove(bean)
    save_db()

# ========= ORDERS + รายงานสรุป =============
@app.get("/orders")
def list_orders(status: Optional[str] = None, customer: Optional[str] = None):
    result = db["orders"]

    if status:
        result = [o for o in result if o["status"] == status]

    if customer:
        result = [o for o in result if customer in o["customer"]]

    return result

@app.get("/stats/grades")
def stats_by_grade():
    summary = []
    for g in db["grades"]:
        beans = [b for b in db["beans"] if b["grade_id"] == g["id"]]

        if not beans:
            continue
        summary.append({
            "grade_id": g["id"],
            "grade_name": g["name"],
            "count": len(beans),
            "total_stock_kg" : sum(b["stock_kg"] for b in beans),
            "avg_price": round(sum(b["price_thb_per_kg"] for b in beans) / len(beans), 2),
            "avg_cupping": round(sum(b["cupping_score"] for b in beans) / len(beans), 2),
        })
    return summary
