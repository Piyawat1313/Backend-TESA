import json
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "robusta-db.json"

with open(DB_PATH, encoding="utf-8") as f:
    db = json.load(f)


def find_by_id(collection: str, item_id: str):
    return next((x for x in db[collection] if x["id"] == item_id), None)

