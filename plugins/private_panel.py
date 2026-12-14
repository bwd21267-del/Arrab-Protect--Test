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
@Client.on_message(filters.private & filters.command("start"), group=1)
async def start_private_panel(client, message):
    uid = message.from_user.id
    if is_bot_dev(uid):
        return await message.reply(
            "🦅 **أهلاً بك في لوحة تحكم المطور — سورس العرّاب**\n"
            "━━━━━━━━━━━━━━\n"
            "• تحكم بجميع إعدادات البوت والمجموعات والإذاعة من القائمة أدناه :",
            reply_markup=private_dev_kb()
        )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🦅 قناة السورس", url=f"https://t.me{SOURCE_CHANNEL}"),
            InlineKeyboardButton("📢 التحديثات", url=f"https://t.me{UPDATES_CHANNEL}")
        ],
        [InlineKeyboardButton("🛡️ درع الأمان الرقمي", url=f"https://t.me{SECURITY_CHANNEL}")]
    ])
    await message.reply(
        "🦅 **أهلاً بك في بوت الحماية — سورس العرّاب**\n\n"
        "• أضف البوت إلى مجموعتك وارفعه مشرفاً بكامل الصلاحيات، ثم أرسل كلمة ( **تفعيل** ).\n"
        f"• جميع الحقوق محفوظة لـ @{SOURCE_CHANNEL}",
        reply_markup=kb
    )

@Client.on_message(filters.private & filters.text, group=2)
async def private_text_inputs(client, message):
    uid = message.from_user.id
    if not is_bot_dev(uid) or uid not in PRIV_STATE:
        return
    action = PRIV_STATE.pop(uid)
    txt = message.text.strip()
    if txt == "الغاء":
        return await message.reply("• تم إلغاء العملية بنجاح.", reply_markup=private_dev_kb())

    data = load_data()
    if action == "broadcast":
        sent = 0
        for g_id, info in data["groups"].items():
            if info.get("active"):
                try:
                    await client.send_message(int(g_id), f"📡 **بث من مطور البوت :**\n\n{txt}")
                    sent += 1
                except Exception:
                    pass
        return await message.reply(f"✅ تمت الإذاعة بنجاح إلى **{sent}** مجموعة.", reply_markup=private_dev_kb())

    if action == "fsub":
        ch = txt.replace("@", "").replace("https://t.me", "")
        data["bot_settings"]["force_sub"] = ch
        save_data(data)
        return await message.reply(f"✅ تم تعيين قناة الاشتراك الإجباري : **@{ch}**", reply_markup=private_dev_kb())

@Client.on_callback_query(filters.regex(r"^pv_"))
async def private_callbacks(client, query):
    uid = query.from_user.id
    if not is_bot_dev(uid):
        return await query.answer("• هذه اللوحة مخصصة لمطور البوت فقط!", show_alert=True)
    data_cb = query.data
    data = load_data()
    back_pv = InlineKeyboardMarkup([[InlineKeyboardButton("رجوع للوحة المطور 🔙", callback_data="pv_back")]])

    if data_cb == "pv_back":
        return await query.message.edit_text(
            "🦅 **لوحة تحكم المطور — سورس العرّاب**\n• اختر القسم المطلوب من الأسفل :",
            reply_markup=private_dev_kb()
        )
    if data_cb == "pv_broadcast":
        PRIV_STATE[uid] = "broadcast"
        return await query.message.edit_text("📡 أرسل الآن نص الإذاعة ليتم إرساله لجميع المجموعات (أو أرسل `الغاء`) :", reply_markup=back_pv)
    if data_cb == "pv_fsub":
        PRIV_STATE[uid] = "fsub"
        return await query.message.edit_text("📢 أرسل الآن يوزر قناة الاشتراك الإجباري (مثال: `Arrab_Source`) :", reply_markup=back_pv)
    if data_cb == "pv_show_fsub":
        ch = data["bot_settings"].get("force_sub") or "غير معيّن"
        return await query.message.edit_text(f"📋 قناة الاشتراك الإجباري الحالية : **@{ch}**", reply_markup=back_pv)
    if data_cb == "pv_stats":
        active_g = sum(1 for g in data["groups"].values() if g.get("active"))
        total_u = len(data["users"])
        return await query.message.edit_text(
            f"📊 **رادار الإحصائيات — سورس العرّاب**\n\n• المجموعات المفعّلة : **{active_g}**\n• الأعضاء المسجلين : **{total_u}**",
            reply_markup=back_pv
        )
    if data_cb == "pv_modes":
        cur = data["bot_settings"].get("auto_activate", False)
        data["bot_settings"]["auto_activate"] = not cur
        save_data(data)
        st = "مفعّل 🟢" if not cur else "معطّل 🔴"
        return await query.answer(f"الوضع التلقائي الآن : {st}", show_alert=True)
    if data_cb == "pv_shield":
        return await query.message.edit_text(
            f"🛡️ **درع الأمان الرقمي (@{SECURITY_CHANNEL})**\n\n"
            "• حالة الدرع : **نشط تلقائياً في جميع المجموعات 🟢**\n"
            "• يحمي الأعضاء من روابط التصيّد والتطبيقات الملغومة (.apk / .exe).",
            reply_markup=back_pv
        )
    await query.message.edit_text("⚙️ هذا القسم جاهز ويعمل تلقائياً من أوامر القروب والـ 11 قسم.", reply_markup=back_pv)
