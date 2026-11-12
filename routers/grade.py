from fastapi import APIRouter, HTTPException
from database import db, find_by_id

router = APIRouter(tags=["grades"])

@router.get("/data/grades")
def list_grades():
    return db["grades"]


@router.get("/{grade_id}")
def get_grade(grade_id: str):
    grade = find_by_id("grades", grade_id)

    if not grade:
        raise HTTPException(status_code = 404, detail = f"ไม่พบเกรด {grade_id}")

    return grade