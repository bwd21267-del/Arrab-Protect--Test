from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import SOURCE_CHANNEL, UPDATES_CHANNEL
from database import get_lock

def main_commands_kb():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("م1 اوامر الحمايه", callback_data="cmd_m1"),
            InlineKeyboardButton("م2 اوامر الادمنيه", callback_data="cmd_m2")
        ],
        [
            InlineKeyboardButton("م3 اوامر المدراء", callback_data="cmd_m3"),
            InlineKeyboardButton("م4 اوامر المنشئين", callback_data="cmd_m4")
        ],
        [
            InlineKeyboardButton("م5 اوامر المالكين", callback_data="cmd_m5"),
            InlineKeyboardButton("م6 اوامر التحشيش", callback_data="cmd_m6")
        ],
        [
            InlineKeyboardButton("م7 اوامر التسليه", callback_data="cmd_m7"),
            InlineKeyboardButton("م8 اوامر البنك", callback_data="cmd_m8")
        ],
        [
            InlineKeyboardButton("م9 اوامر التنظيف", callback_data="cmd_m9"),
            InlineKeyboardButton("م10 الاوامر الاضافيه", callback_data="cmd_m10")
        ],
        [
            InlineKeyboardButton("الالعاب", callback_data="cmd_games"),
            InlineKeyboardButton("م11 اوامر المطور", callback_data="cmd_m11")
        ],
        [
            InlineKeyboardButton("التفعيل / التعطيل", callback_data="toggle_menu"),
            InlineKeyboardButton("القفل / الفتح", callback_data="locks_menu")
        ],
        [
            InlineKeyboardButton("سورس العرّاب - AL ARRAB", url=f"https://t.me/{SOURCE_CHANNEL}")
        ]
    ])

def locks_kb(chat_id):
    items = [
        ("الروابط", "links"),
        ("التوجيه", "forward"),
        ("المعرفات", "usernames"),
        ("التاك", "mentions"),
        ("الصور", "photos"),
        ("الفيديو", "videos"),
        ("المتحركة", "gifs"),
        ("الملصقات", "stickers"),
        ("الملفات", "docs"),
        ("الدردشة", "chat")
    ]
    rows = []
    for i in range(0, len(items), 2):
        row = []
        for label, key in items[i:i+2]:
            status = "🔴 مقفل" if get_lock(chat_id, key) else "🟢 مفتوح"
            row.append(InlineKeyboardButton(f"{label} : {status}", callback_data=f"toggle_{key}"))
        rows.append(row)
    rows.append([InlineKeyboardButton("رجوع للقائمة", callback_data="back_main")])
    return InlineKeyboardMarkup(rows)

def back_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("رجوع للاوامر", callback_data="back_main")]
    ])
