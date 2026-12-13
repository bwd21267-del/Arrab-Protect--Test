import json
import os

DB_FILE = "arrab_data.json"

def load_data():
    if not os.path.exists(DB_FILE):
        return {"groups": {}, "users": {}}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_group_active(chat_id):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("active", False)

def set_group_active(chat_id, status: bool):
    data = load_data()
    cid = str(chat_id)
    if cid not in data["groups"]:
        data["groups"][cid] = {"active": status, "locks": {}, "features": {"games": True, "ai": True, "antiphishing": True}}
    else:
        data["groups"][cid]["active"] = status
    save_data(data)

def get_lock(chat_id, lock_name):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("locks", {}).get(lock_name, False)

def toggle_lock(chat_id, lock_name):
    data = load_data()
    cid = str(chat_id)
    if cid not in data["groups"]:
        set_group_active(chat_id, True)
        data = load_data()
    current = data["groups"][cid]["locks"].get(lock_name, False)
    data["groups"][cid]["locks"][lock_name] = not current
    save_data(data)
    return not current

def add_points(user_id, pts=1):
    data = load_data()
    uid = str(user_id)
    data["users"][uid] = data["users"].get(uid, 0) + pts
    save_data(data)
    return data["users"][uid]

def get_points(user_id):
    data = load_data()
    return data["users"].get(str(user_id), 0)
