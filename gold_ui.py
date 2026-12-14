import aiohttp
from config import BOT_TOKEN, SOURCE_CHANNEL, UPDATES_CHANNEL
from database import get_lock

def api_url(method):
    s = chr(47)
    return f"https:{s}{s}api.telegram.org{s}bot{BOT_TOKEN}{s}{method}"

def tg_link(username):
    s = chr(47)
    return f"https:{s}{s}t.me{s}{username}"

async def send_or_edit_menu(chat_id, msg_id, is_edit=False):
    endpoint = "editMessageText" if is_edit else "sendMessage"
    s_url = tg_link(SOURCE_CHANNEL)
    u_url = tg_link(UPDATES_CHANNEL)
    text = (
        f"🦅 <b>أهلاً بك في لوحة تحكم سورس العرّاب</b>\n"
        f"• اختر القسم المطلوب من القائمة بالأسفل :\n\n"
        f"⚡ <a href='{s_url}'>قناة السورس</a>  |  "
        f"📢 <a href='{u_url}'>قناة التحديثات</a>"
    )
    kb = {
        "inline_keyboard": [
            [{"text": "1 اوامر الحمايه", "callback_data": "cmd_m1", "style": "primary"},
             {"text": "2 اوامر الادمنيه", "callback_data": "cmd_m2", "style": "primary"}],
            [{"text": "3 اوامر المدراء", "callback_data": "cmd_m3", "style": "primary"},
             {"text": "4 اوامر المنشئين", "callback_data": "cmd_m4", "style": "primary"}],
            [{"text": "5 اوامر المالكين", "callback_data": "cmd_m5", "style": "primary"},
             {"text": "6 اوامر التحشيش", "callback_data": "cmd_m6", "style": "primary"}],
            [{"text": "7 اوامر التسليه", "callback_data": "cmd_m7", "style": "primary"},
             {"text": "8 اوامر البنك", "callback_data": "cmd_m8", "style": "primary"}],
            [{"text": "9 اوامر التنظيف", "callback_data": "cmd_m9", "style": "primary"},
             {"text": "10 الاوامر الاضافيه", "callback_data": "cmd_m10", "style": "primary"}],
            [{"text": "الالعاب", "callback_data": "cmd_games", "style": "primary"},
             {"text": "11 اوامر المطور", "callback_data": "cmd_m11", "style": "primary"}],
            [{"text": "التفعيل / التعطيل", "callback_data": "toggle_menu", "style": "success"},
             {"text": "القفل / الفتح", "callback_data": "locks_menu", "style": "danger"}],
            [{"text": "🦅 سورس العرّاب - AL ARRAB", "url": s_url, "style": "primary"}]
        ]
    }
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": kb
    }
    if is_edit:
        payload["message_id"] = msg_id
    else:
        payload["reply_to_message_id"] = msg_id
    async with aiohttp.ClientSession() as session:
        async with session.post(api_url(endpoint), json=payload) as resp:
            return await resp.json()

async def send_or_edit_locks(chat_id, msg_id):
    items = [
        ("الروابط", "links"), ("التوجيه", "forward"),
        ("المعرفات", "usernames"), ("التاك", "mentions"),
        ("الصور", "photos"), ("الفيديو", "videos"),
        ("المتحركة", "gifs"), ("الملصقات", "stickers"),
        ("الملفات", "docs"), ("الدردشة", "chat")
    ]
    rows = []
    for i in range(0, len(items), 2):
        row = []
        for label, key in items[i:i+2]:
            locked = get_lock(chat_id, key)
            status = "مقفل" if locked else "مفتوح"
            color = "danger" if locked else "success"
            row.append({"text": f"{label} : {status}", "callback_data": f"toggle_{key}", "style": color})
        rows.append(row)
    rows.append([{"text": "رجوع للقائمة", "callback_data": "back_main", "style": "primary"}])
    payload = {
        "chat_id": chat_id,
        "message_id": msg_id,
        "text": "🔐 <b>لوحة التحكم بالقفل والفتح الفوري</b>\n• اضغط على أي زر لتغيير حالته :",
        "parse_mode": "HTML",
        "reply_markup": {"inline_keyboard": rows}
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(api_url("editMessageText"), json=payload) as resp:
            return await resp.json()
