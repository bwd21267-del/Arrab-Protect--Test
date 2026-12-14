from pyrogram import Client, filters
from config import OWNER_ID, SECURITY_CHANNEL
from database import (
    is_group_active, get_user_rank, RANKS, get_lock, set_lock,
    resolve_command, load_data, save_data, ensure_group, add_points
)

LOCK_MAP = {
    "الروابط": "links",
    "التوجيه": "forward",
    "المعرفات": "usernames",
    "التاك": "mentions",
    "الصور": "photos",
    "الفيديو": "videos",
    "المتحركة": "gifs",
    "الملصقات": "stickers",
    "الملفات": "docs",
    "الدردشة": "chat"
}

PHISHING_KEYWORDS = [
    "t.me/+", "session", "free-stars", "gift-claim",
    "ton-airdrop", "login-tg", "telegram-verify", "nitro-free"
]

DANGEROUS_EXTS = (".apk", ".exe", ".bat", ".scr", ".cmd", ".vbs", ".ps1")

def is_staff(chat_id, user_id):
    r = get_user_rank(chat_id, user_id, OWNER_ID)
    return RANKS.get(r, 0) >= 2

def is_vip_or_staff(chat_id, user_id):
    r = get_user_rank(chat_id, user_id, OWNER_ID)
    return RANKS.get(r, 0) >= 1

@Client.on_message(filters.group & filters.text, group=3)
async def text_locks_and_security(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    cmd = resolve_command(cid, message.text)

    if cmd == "فحص" and message.reply_to_message:
        rep = message.reply_to_message
        rep_txt = (rep.text or rep.caption or "").lower()
        if rep.document and rep.document.file_name:
            fname = rep.document.file_name.lower()
            if fname.endswith(DANGEROUS_EXTS):
                return await message.reply(
                    f"🚨 **تقرير درع الأمان الرقمي (@{SECURITY_CHANNEL})**\n\n"
                    f"• النتيجة : **ملف خطير / غير موثوق!**\n"
                    f"• الصيغة : `{fname}` — يُنصح بعدم تثبيت تطبيقات من خارج المتاجر الرسمية."
                )
            return await message.reply(f"✅ **تقرير درع الأمان :** الملف `{fname}` لا يحمل صيغة تنفيذية خطيرة ظاهرياً.")
        if any(k in rep_txt for k in PHISHING_KEYWORDS):
            return await message.reply(
                f"🚨 **تقرير درع الأمان الرقمي (@{SECURITY_CHANNEL})**\n\n"
                f"• النتيجة : **رابط تصيّد واحتيال مشبوه!**\n"
                f"• التحذير : لا تفتح الرابط ولا تدخل رمز التحقق الخاص بحسابك أبداً."
            )
        if "http://" in rep_txt or "https://" in rep_txt:
            return await message.reply("🔍 **تقرير درع الأمان :** الرابط عادي، تأكد دائماً من اسم النطاق الرسمي قبل تسجيل الدخول.")
        return await message.reply("• رد بكلمة **فحص** على رسالة تحتوي على رابط أو ملف لفحصها.")

    if not is_staff(cid, uid):
        if cmd in ["القوانين", "الترحيب"]:
            data = load_data()
            g = data["groups"].get(str(cid), {})
            return await message.reply(g.get("rules" if cmd == "القوانين" else "welcome", "غير معيّن."))
        return

    if cmd == "قفل الكل":
        for key in LOCK_MAP.values():
            set_lock(cid, key, True)
        return await message.reply("🔒 تم **قفل جميع الوسائط والدردشة** في المجموعة بنجاح.")

    if cmd == "فتح الكل":
        for key in LOCK_MAP.values():
            set_lock(cid, key, False)
        return await message.reply("🔓 تم **فتح جميع الوسائط والدردشة** في المجموعة بنجاح.")

    for label, key in LOCK_MAP.items():
        if cmd == f"قفل {label}":
            set_lock(cid, key, True)
            return await message.reply(f"🔴 تم **قفل {label}** في المجموعة بنجاح.")
        if cmd == f"فتح {label}":
            set_lock(cid, key, False)
            return await message.reply(f"🟢 تم **فتح {label}** في المجموعة بنجاح.")

    if cmd.startswith("تعيين الترحيب "):
        w_text = message.text.split(" ", 2)[2]
        data = load_data()
        g = ensure_group(data, cid)
        g["welcome"] = w_text
        save_data(data)
        return await message.reply("✅ تم حفظ رسالة الترحيب الجديدة بنجاح.")

    if cmd.startswith("تعيين القوانين "):
        r_text = message.text.split(" ", 2)[2]
        data = load_data()
        g = ensure_group(data, cid)
        g["rules"] = r_text
        save_data(data)
        return await message.reply("✅ تم حفظ قوانين المجموعة بنجاح.")

@Client.on_message(filters.group, group=1)
async def shield_and_auto_delete(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    add_points(uid, 1)

    if is_vip_or_staff(cid, uid):
        return

    text = message.text or message.caption or ""
    low = text.lower()

    if any(k in low for k in PHISHING_KEYWORDS):
        await message.delete()
        return await message.reply(
            f"🛡️ **تنبيه درع الأمان الرقمي — سورس العرّاب**\n"
            f"• تم حذف رابط تصيّد مشبوه أرسله {message.from_user.mention} لحماية الأعضاء.\n"
            f"• قناة الأمان : @{SECURITY_CHANNEL}"
        )

    if message.document and message.document.file_name:
        if message.document.file_name.lower().endswith(DANGEROUS_EXTS):
            await message.delete()
            return await message.reply(
                f"🛡️ **تنبيه درع الأمان الرقمي — سورس العرّاب**\n"
                f"• يمنع إرسال ملفات التطبيقات والملفات التنفيذية المجهولة لحماية الأعضاء من الاختراق.\n"
                f"• قناة الأمان : @{SECURITY_CHANNEL}"
            )

    if get_lock(cid, "chat"):
        return await message.delete()
    if get_lock(cid, "links") and ("http://" in low or "https://" in low or "t.me/" in low):
        return await message.delete()
    if get_lock(cid, "usernames") and "@" in text:
        return await message.delete()
    if get_lock(cid, "forward") and message.forward_date:
        return await message.delete()
    if get_lock(cid, "photos") and message.photo:
        return await message.delete()
    if get_lock(cid, "videos") and message.video:
        return await message.delete()
    if get_lock(cid, "gifs") and message.animation:
        return await message.delete()
    if get_lock(cid, "stickers") and message.sticker:
        return await message.delete()
    if get_lock(cid, "docs") and message.document:
        return await message.delete()
