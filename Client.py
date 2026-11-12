import requests

BASE = "http://127.0.0.1:8000"

#  1) GET ทั้งหมด + กรอง + เรียง
r = requests.get(f"{BASE}/beans", params={
    "available": True,
    "sort": "cupping_score",
    "order": "desc",
    "limit": 5,
})

print("Status:", r.status_code)
for b in r.json()["data"]:
    print(f'{b["id"]} {b["name"]:<20} คะแนน {b["cupping_score"]} {b["price_thb_per_kg"]} บาท/กก.')

# 2) GET รายการเดียว พร้อมข้อมูลเกรดและไร่
bean = requests.get(f"{BASE}/beans/RB001", params={"expand": True}).json()
print("\nRB001 มาจาก", bean["farm"]["name"], "จ.", bean["farm"]["province"])


# 3) POST เพิ่มสินค้าใหม่
new = {
    "name": "ทดลองคั่วพิเศษ PR",
    "grade_id": "PR",
    "farm_id": "F003",
    "process": "Honey",
    "screen_size": 17,
    "moisture_percent": 11.8,
    "defect_percent": 0.6,
    "cupping_score": 78.5,
    "flavor_notes": ["โกโก้", "น้ำผึ้ง"],
    "harvest_year": 2026,
    "price_thb_per_kg": 320,
    "stock_kg": 150,
}
r= requests.post(f"{BASE}/beans", json=new)
created = r.json()
print("\nสร้างใหม่:", r.status_code, created["id"])


# 4) PATCH แก้สต็อก
r = requests.patch(f"{BASE}/beans/{created["id"]}", json={"stock_kg": 0})
print("หลังแก้ available =", r.json()["available"])


# 5) DELETE
r = requests.delete(f"{BASE}/beans/{created['id']}")
print("ลบแล้ว status:", r.status_code)

# 6) จัดการ error
r = requests.get(f"{BASE}/beans/RB999")
if r.status_code == 404:
    print("\nError:", r.json()["detail"])

# 7) รายงานสรุปตามเกรด
print("\nสรุปผลตามเกรด")
for s in requests.get(f"{BASE}/stats/grades").json():
    print(f'{s["grade_id"]:<7} {s["count"]:>2} รายการ stock {s["total_stock_kg"]:>6} kg. ราคาเฉลี่ย {s["avg_price"]}')