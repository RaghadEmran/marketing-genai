import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict
from app.config import DATA_DIR

DB_PATH = os.path.join(DATA_DIR, "db.json")


def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"


def ensure_db() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DB_PATH):
        with open(DB_PATH, "w", encoding="utf-8") as f:
            json.dump({"clients": {}, "campaigns": {}}, f, ensure_ascii=False, indent=2)


def load_db() -> Dict[str, Any]:
    ensure_db()
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_db(db: Dict[str, Any]) -> None:
    ensure_db()
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)


def create_client(name: str) -> str:
    db = load_db()
    client_id = str(uuid.uuid4())
    db["clients"][client_id] = {"id": client_id, "name": name, "created_at": _now()}
    save_db(db)
    return client_id


def list_clients() -> Dict[str, Any]:
    return load_db()["clients"]


def create_campaign(client_id: str, name: str) -> str:
    db = load_db()
    campaign_id = str(uuid.uuid4())
    db["campaigns"][campaign_id] = {
        "id": campaign_id,
        "client_id": client_id,
        "name": name,
        "created_at": _now(),
        "brief": {
            "platform": "Instagram",
            "tone": "Casual",
            "language": "Arabic",
            "audience": "General",
            "goal": "Awareness",
        },
        "history": [],
        "files": [],
    }
    save_db(db)
    return campaign_id


def list_campaigns(client_id: str) -> Dict[str, Any]:
    db = load_db()
    return {cid: c for cid, c in db["campaigns"].items() if c["client_id"] == client_id}


def get_campaign(campaign_id: str) -> Dict[str, Any]:
    return load_db()["campaigns"][campaign_id]


def update_campaign_brief(campaign_id: str, brief: Dict[str, Any]) -> None:
    db = load_db()
    db["campaigns"][campaign_id]["brief"] = brief
    save_db(db)
