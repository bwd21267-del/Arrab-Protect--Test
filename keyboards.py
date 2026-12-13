from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import SOURCE_CHANNEL, UPDATES_CHANNEL
from database import get_lock

def main_commands_kb():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("• م1 الحماية •", callback_data="cmd_m1"),
            InlineKeyboardButton("• م2 الإدارة •", callback_data="cmd_m2")
        ],
        [
            InlineKeyboardButton("• م3 التسلية والألعاب •", callback_data="cmd_m3"),
            InlineKeyboardButton("• م4 درع الأمان •", callback_data="cmd_m4")
        ],
        [
            InlineKeyboardButton("• القفل / الفتح 🟢🔴 •", callback_data="locks_menu"),
            InlineKeyboardButton("• الألعاب السريعة •", callback_data="games_menu")
        ],
        [
            InlineKeyboardButton("🦅 سورس العرّاب", url=f"https://t.me/{SOURCE_CHANNEL}"),
            InlineKeyboardButton("📢 التحديثات", url=f"https://t.me/{UPDATES_CHANNEL}")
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
    rows.append([InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="back_main")])
    return InlineKeyboardMarkup(rows)

def back_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 رجوع للأوامر", callback_data="back_main")]
    ])
