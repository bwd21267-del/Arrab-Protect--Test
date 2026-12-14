import json
import os

DB_FILE = "arrab_data.json"

RANKS = {
    "source_dev": 7,
    "dev": 6,
    "owner": 5,
    "creator": 4,
    "manager": 3,
    "admin": 2,
    "vip": 1,
    "member": 0
}

RANK_NAMES = {
    "source_dev": "مطور السورس الأساسي",
    "dev": "مطور البوت",
    "owner": "مالك المجموعة",
    "creator": "منشئ",
    "manager": "مدير",
    "admin": "أدمن",
    "vip": "مميز",
    "member": "عضو"
}

def load_data():
    if not os.path.exists(DB_FILE):
        return {
            "groups": {},
            "users": {},
            "bot_settings": {
                "auto_activate": False,
                "force_sub": "",
                "global_banned": [],
                "global_muted": [],
                "global_replies": {},
                "is_vip_bot": False
            }
        }
    with open(DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "bot_settings" not in data:
        data["bot_settings"] = {
            "auto_activate": False,
            "force_sub": "",
            "global_banned": [],
            "global_muted": [],
            "global_replies": {},
            "is_vip_bot": False
        }
    return data

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def ensure_group(data, chat_id):
    cid = str(chat_id)
    if cid not in data["groups"]:
        data["groups"][cid] = {
            "active": False,
            "locks": {},
            "toggles": {
                "id_cmd": True, "welcome": True, "games": True,
                "replies": True, "warn": True, "kickme": True,
                "bio": True, "demote_me": True, "dev_call": True,
                "owner_call": True, "decor": True, "fun": True
            },
            "ranks": {},
            "aliases": {},
            "banned_words": [],
            "welcome_text": "أهلاً بك يا {name} في مجموعتنا 🦅",
            "rules_text": "الالتزام بالاحترام وعدم إرسال الروابط المشبوهة."
        }
    return data["groups"][cid]

def ensure_user(data, user_id):
    uid = str(user_id)
    if uid not in data["users"]:
        data["users"][uid] = {
            "bank_acc": False,
            "money": 0,
            "loan": 0,
            "points": 0,
            "msgs": 0,
            "steals": 0,
            "items": {}
        }
    return data["users"][uid]
def is_group_active(chat_id):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("active", False)

def set_group_active(chat_id, status: bool):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["active"] = status
    save_data(data)

def get_user_rank(chat_id, user_id, owner_id, source_dev_id):
    if user_id == source_dev_id:
        return "source_dev"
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
    cur = get_lock(chat_id, lock_name)
    set_lock(chat_id, lock_name, not cur)
    return not cur

def get_toggle(chat_id, tog_name):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("toggles", {}).get(tog_name, True)

def toggle_feature(chat_id, tog_name):
    data = load_data()
    g = ensure_group(data, chat_id)
    cur = g["toggles"].get(tog_name, True)
    g["toggles"][tog_name] = not cur
    save_data(data)
    return not cur

def add_alias(chat_id, new_cmd, old_cmd):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["aliases"][new_cmd.strip()] = old_cmd.strip()
    save_data(data)

def remove_alias(chat_id, new_cmd):
    data = load_data()
    g = ensure_group(data, chat_id)
    ok = g["aliases"].pop(new_cmd.strip(), None)
    save_data(data)
    return ok is not None

def resolve_command(chat_id, text):
    if not text:
        return ""
    clean = text.strip()
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("aliases", {}).get(clean, clean)

def get_aliases(chat_id):
    data = load_data()
    return data["groups"].get(str(chat_id), {}).get("aliases", {})

def clear_aliases(chat_id):
    data = load_data()
    g = ensure_group(data, chat_id)
    g["aliases"] = {}
    save_data(data)

def add_stat(user_id, field, amount=1):
    data = load_data()
    u = ensure_user(data, user_id)
    u[field] = max(0, u.get(field, 0) + amount)
    save_data(data)
    return u[field]

def get_user_info(user_id):
    data = load_data()
    return ensure_user(data, user_id)

def update_user_field(user_id, field, value):
    data = load_data()
    u = ensure_user(data, user_id)
    u[field] = value
    save_data(data)
