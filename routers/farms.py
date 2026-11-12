from fastapi import APIRouter, HTTPException
from database import db, find_by_id
from typing import Optional

router = APIRouter(tags=["farms"])

@router.get("/farms")
def list_farms(province: Optional[str] = None, organic: Optional[bool] = None):
    result = db["farms"]

    if province:
        result = [f for f in result if f["province"] == province]

    if organic is not None:
        result = [f for f in result if f["certified_orgenic"] == organic]

    return result

@router.get("/farms/{farm_id}/beans")
def beans_of_farm(farm_id: str):
    if not find_by_id("farms", farm_id):
        raise HTTPException(404, f"ไม่พบไร่ {farm_id}")

    return [b for b in db["beans"] if b["farm_id"] == farm_id]

