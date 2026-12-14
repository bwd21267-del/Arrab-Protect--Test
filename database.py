import json
import os

DB_FILE = "arrab_data.json"

RANKS = {
    "dev": 6,
    "owner": 5,
    "creator": 4,
    "manager": 3,
    "admin": 2,
    "vip": 1,
    "member": 0
}

RANK_NAMES = {
    "dev": "المطور الأساسي",
    "owner": "مالك المجموعة",
    "creator": "منشئ",
    "manager": "مدير",
    "admin": "أدمن",
    "vip": "مميز",
    "member": "عضو"
}

def load_data():
    if not os.path.exists(DB_FILE):
        return {"groups": {}, "users": {}}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def ensure_group(data, chat_id):
    cid = str(chat_id)
    if cid not in data["groups"]:
        data["groups"][cid] = {
            "active": False,
            "locks": {},
            "ranks": {},
            "aliases": {},
            "welcome": "أهلاً بك يا {name} في مجموعتنا 🦅",
            "rules": "الالتزام بالاحترام وعدم إرسال الروابط المشبوهة.",
            "shield": True
        }
    return data["groups"][cid]

def is_group_active(chat_id):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("active", False)

def set_group_active(chat_id, status: bool):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["active"] = status
    save_data(data)

def get_user_rank(chat_id, user_id, owner_id):
    if user_id == owner_id:
        return "dev"
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("ranks", {}).get(str(user_id), "member")

def set_user_rank(chat_id, user_id, rank_key):
    data = load_data()
    g = ensure_group(data, chat_id)
    if rank_key == "member":
        g["ranks"].pop(str(user_id), None)
    else:
        g["ranks"][str(user_id)] = rank_key
    save_data(data)

def get_rank_list(chat_id, rank_key):
    data = load_data()
    ranks = data["groups"].get(str(chat_id), {}).get("ranks", {})
    return [int(uid) for uid, r in ranks.items() if r == rank_key]

def get_lock(chat_id, lock_name):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("locks", {}).get(lock_name, False)

def set_lock(chat_id, lock_name, status: bool):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["locks"][lock_name] = status
    save_data(data)

def toggle_lock(chat_id, lock_name):
    current = get_lock(chat_id, lock_name)
    set_lock(chat_id, lock_name, not current)
    return not current

def add_alias(chat_id, new_cmd, old_cmd):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["aliases"][new_cmd.strip()] = old_cmd.strip()
    save_data(data)

def remove_alias(chat_id, new_cmd):
    data = load_data()
    g = ensure_group(data, chat_id)
    removed = g["aliases"].pop(new_cmd.strip(), None)
    save_data(data)
    return removed is not None

def resolve_command(chat_id, text):
    if not text:
        return ""
    clean = text.strip()
    data = load_data()
    aliases = data["groups"].get(str(chat_id), {}).get("aliases", {})
    return aliases.get(clean, clean)

def get_aliases(chat_id):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("aliases", {})

def clear_aliases(chat_id):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["aliases"] = {}
    save_data(data)

def add_points(user_id, pts=1):
    data = load_data()
    uid = str(user_id)
    data["users"][uid] = data["users"].get(uid, 0) + pts
    save_data(data)
    return data["users"][uid]

def set_points(user_id, pts):
    data = load_data()
    data["users"][str(user_id)] = max(0, pts)
    save_data(data)

def get_points(user_id):
    data = load_data()
    return data["users"].get(str(user_id), 0)

def get_top_users(limit=10):
    data = load_data()
    sorted_u = sorted(data["users"].items(), key=lambda x: x[1], reverse=True)
    return sorted_u[:limit]
