from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import OWNER_ID, SOURCE_DEV_ID, SOURCE_CHANNEL, UPDATES_CHANNEL, SECURITY_CHANNEL
from database import load_data, save_data

PRIV_STATE = {}

def is_bot_dev(user_id):
    return user_id in [OWNER_ID, SOURCE_DEV_ID]

def private_dev_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("هوية واسم البوت 🦅", callback_data="pv_identity")],
        [
            InlineKeyboardButton("بوابة الاشتراك الإجباري 📢", callback_data="pv_fsub"),
            InlineKeyboardButton("مركز البث والإذاعة 📡", callback_data="pv_broadcast")
        ],
        [InlineKeyboardButton("عرض اشتراك البوت الحالي 📋", callback_data="pv_show_fsub")],
        [
            InlineKeyboardButton("إدارة المجموعات 🏛️", callback_data="pv_groups"),
            InlineKeyboardButton("رادار الإحصائيات 📊", callback_data="pv_stats")
        ],
        [InlineKeyboardButton("توب الكروبات النشطة 🏆", callback_data="pv_top_groups")],
        [
            InlineKeyboardButton("أدوات التصفير 🧹", callback_data="pv_wipe"),
            InlineKeyboardButton("ضبط أوضاع التشغيل ⚙️", callback_data="pv_modes")
        ],
        [InlineKeyboardButton("طاقم تطوير البوت 👑", callback_data="pv_staff")],
        [
            InlineKeyboardButton("تخصيص الكليشات 🎨", callback_data="pv_texts"),
            InlineKeyboardButton("نقل ملكية البوت 🔑", callback_data="pv_transfer")
        ],
        [
            InlineKeyboardButton("تنظيف المشتركين 🗑️", callback_data="pv_clean_users"),
            InlineKeyboardButton("تنظيف المجموعات 🗑️", callback_data="pv_clean_groups")
        ],
        [InlineKeyboardButton("🛡️ درع الأمان الرقمي (@Amnsf1)", callback_data="pv_shield")],
        [
            InlineKeyboardButton("ذاكرة الردود العامة 💬", callback_data="pv_replies"),
            InlineKeyboardButton("تحديث نواة العرّاب ⚡", callback_data="pv_update")
        ]
    ])
