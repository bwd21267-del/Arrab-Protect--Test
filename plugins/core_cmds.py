from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.enums import ChatMemberStatus
from config import OWNER_ID, SOURCE_CHANNEL, SECURITY_CHANNEL
from database import (
    is_group_active, set_group_active, get_user_rank, set_user_rank, RANKS,
    toggle_lock, add_alias, remove_alias, get_aliases, clear_aliases,
    resolve_command, load_data
)
from gold_ui import send_or_edit_menu, send_or_edit_locks

PENDING_ALIAS = {}

async def has_admin_power(client, chat_id, user_id):
    if user_id == OWNER_ID:
        return True
    r = get_user_rank(chat_id, user_id, OWNER_ID)
    if RANKS.get(r, 0) >= 2:
        return True
    try:
        m = await client.get_chat_member(chat_id, user_id)
        return m.status in [ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR]
    except Exception:
        return False

@Client.on_message(filters.group & filters.text, group=0)
async def core_and_alias_handler(client, message):
    if not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    raw_text = message.text.strip()
    state_key = f"{cid}_{uid}"

    if state_key in PENDING_ALIAS:
        step_info = PENDING_ALIAS[state_key]
        if raw_text == "الغاء":
            del PENDING_ALIAS[state_key]
            return await message.reply("• تم إلغاء عملية إضافة الأمر بنجاح.")
        if step_info["step"] == 1:
            PENDING_ALIAS[state_key] = {"step": 2, "new_cmd": raw_text}
            return await message.reply(
                f"• ممتاز! الأمر الجديد هو : **`{raw_text}`**\n"
                f"• أرسل الآن **الاسم القديم (الأساسي)** للأمر المراد ربطه به (مثال: `تنزيل الكل`) :"
            )
        elif step_info["step"] == 2:
            new_cmd = step_info["new_cmd"]
            add_alias(cid, new_cmd, raw_text)
            del PENDING_ALIAS[state_key]
            return await message.reply(
                f"✅ **تم حفظ الأمر المضاف بنجاح!**\n\n"
                f"• الأمر الجديد : `{new_cmd}`\n"
                f"• مرتبط بالأمر : `{raw_text}`\n"
                f"• ملاحظة : كلا الأمرين يعملان معاً دون إلغاء القديم."
            )

    cmd = resolve_command(cid, raw_text)

    if cmd in ["تفعيل", "تفعيل البوت"]:
        if not await has_admin_power(client, cid, uid):
            return await message.reply("• عذراً، هذا الأمر مخصص للمشرفين والمدراء فقط.")
        if is_group_active(cid):
            return await message.reply("• المجموعة مفعّلة من قبل في سورس العرّاب 🦅")
        set_group_active(cid, True)
        if uid != OWNER_ID:
            set_user_rank(cid, uid, "owner")
        return await message.reply(
            f"🦅 **تم تفعيل المجموعة بنجاح في سورس العرّاب!**\n\n"
            f"• تم منحك رتبة **مالك المجموعة** تلقائياً.\n"
            f"• أرسل كلمة ( **الاوامر** ) لعرض لوحة التحكم الكاملة.\n"
            f"• قناة السورس : @{SOURCE_CHANNEL}"
        )

    if not is_group_active(cid):
        return

    if cmd in ["تعطيل", "تعطيل البوت"]:
        if not await has_admin_power(client, cid, uid):
            return
        set_group_active(cid, False)
        return await message.reply("• تم تعطيل البوت في هذه المجموعة بنجاح.")

    if cmd in ["الاوامر", "الأوامر", "اوامر"]:
        return await send_or_edit_menu(cid, message.id, False)

    if cmd == "اضف امر":
        if not await has_admin_power(client, cid, uid):
            return await message.reply("• عذراً، هذا الأمر للإدارة فقط.")
        PENDING_ALIAS[state_key] = {"step": 1}
        return await message.reply(
            "• حسناً، أرسل لي **الأمر الجديد (الاختصار)** الآن (مثال: `تك`) :\n"
            "• *(أو أرسل `الغاء` للتراجع)*"
        )

    if cmd.startswith("مسح امر "):
        if not await has_admin_power(client, cid, uid):
            return
        target_alias = raw_text.split(" ", 2)[2].strip()
        if remove_alias(cid, target_alias):
            return await message.reply(f"🗑️ تم حذف الاختصار **`{target_alias}`** بنجاح.")
        return await message.reply("• لم يتم العثور على هذا الاختصار في القائمة.")

    if cmd == "الاوامر المضافه":
        aliases = get_aliases(cid)
        if not aliases:
            return await message.reply("• لا توجد أوامر مضافة في هذه المجموعة حالياً.")
        lines = ["📋 **قائمة الأوامر المضافة (الاختصارات) :**\n"]
        for k, v in aliases.items():
            lines.append(f"• `{k}` ⬅️ `{v}`")
        return await message.reply("\n".join(lines))

    if cmd == "مسح الاوامر المضافه":
        if not await has_admin_power(client, cid, uid):
            return
        clear_aliases(cid)
        return await message.reply("🗑️ تم مسح جميع الأوامر المضافة في المجموعة بنجاح.")

    if uid == OWNER_ID:
        if cmd == "الاحصائيات":
            data = load_data()
            active_g = sum(1 for g in data["groups"].values() if g.get("active"))
            total_u = len(data["users"])
            return await message.reply(
                f"📊 **إحصائيات سورس العرّاب — AL ARRAB**\n\n"
                f"• المجموعات المفعّلة : **{active_g}**\n"
                f"• إجمالي الأعضاء المسجلين : **{total_u}**"
            )
        if cmd.startswith("اذاعة "):
            msg_to_send = raw_text.split(" ", 1)[1]
            data = load_data()
            sent = 0
            for g_id, info in data["groups"].items():
                if info.get("active"):
                    try:
                        await client.send_message(int(g_id), f"📢 **إذاعة من مطور سورس العرّاب :**\n\n{msg_to_send}")
                        sent += 1
                    except Exception:
                        pass
            return await message.reply(f"✅ تمت الإذاعة بنجاح إلى **{sent}** مجموعة مفعّلة.")

@Client.on_callback_query()
async def all_callbacks(client, query):
    cid = query.message.chat.id
    uid = query.from_user.id
    data = query.data

    back_btn = InlineKeyboardMarkup([[InlineKeyboardButton("رجوع للاوامر", callback_data="back_main")]])

    menus = {
        "cmd_m1": "🛡️ **1 — أوامر الحماية :**\n\n• `تفعيل` / `تعطيل`\n• `طرد` / `حظر` / `فك الحظر` (بالرد)\n• `كتم` / `الغاء الكتم` (بالرد)\n• `تقييد` / `الغاء التقييد` (بالرد)",
        "cmd_m2": "👮 **2 — أوامر الأدمنية :**\n\n• `رفع ادمن` / `تنزيل ادمن` (بالرد)\n• `تنزيل الكل` (سحب جميع الرتب بالرد)\n• `الادمنيه` / `تثبيت` / `الغاء التثبيت` / `مسح`",
        "cmd_m3": "🎖️ **3 — أوامر المدراء :**\n\n• `رفع مدير` / `تنزيل مدير` (بالرد)\n• `رفع مميز` / `تنزيل مميز` (بالرد)\n• `قفل الكل` / `فتح الكل`\n• `المدراء` / `المميزين`",
        "cmd_m4": "👑 **4 — أوامر المنشئين :**\n\n• `رفع منشئ` / `تنزيل منشئ` (بالرد)\n• `تعيين الترحيب` + النص\n• `تعيين القوانين` + النص\n• `المنشئين` / `الترحيب` / `القوانين`",
        "cmd_m5": "💎 **5 — أوامر المالكين :**\n\n• `رفع مالك` / `تنزيل مالك` (بالرد)\n• `المالكين` / `رتبتي`",
        "cmd_m6": "🎭 **6 — أوامر التحشيش :**\n\n• `زواج` / `طلاق` (بالرد)\n• `نسبة الحب` / `نسبة الجمال` / `نسبة الرجولة`\n• `كشف` (بالرد)",
        "cmd_m7": "🎪 **7 — أوامر التسلية :**\n\n• `ايدي` : بطاقتك الكاملة\n• `بوت` / `كيفك` / `هلا`\n• `غنيلي` / `نكتة` / `حكمة`",
        "cmd_m8": "💰 **8 — أوامر البنك :**\n\n• `راتب` / `بخشيش` / `رصيدي`\n• `استثمار` + المبلغ / `مضاربة` + المبلغ\n• `سرقة` (بالرد) / `تحويل` + المبلغ (بالرد)\n• `التوب` : أغنى 10 أعضاء",
        "cmd_m9": "🧹 **9 — أوامر التنظيف والاختصارات :**\n\n• `مسح` (بالرد)\n• `اضف امر` : إضافة اختصار مخصص\n• `مسح امر` + الاختصار\n• `الاوامر المضافه` / `مسح الاوامر المضافه`",
        "cmd_m10": f"🛡️ **10 — درع الأمان الرقمي (حصري) :**\n\n• حذف روابط التصيد والاحتيال تلقائياً.\n• منع الملفات التطبيقية المجهولة (.apk / .exe).\n• `فحص` (بالرد على أي رابط أو ملف لفحصه).\n• قناة الأمان : @{SECURITY_CHANNEL}",
        "cmd_m11": "🦅 **11 — أوامر المطور الأساسي :**\n\n• `الاحصائيات` : إحصائيات السورس\n• `اذاعة` + الرسالة : نشر لجميع المجموعات\n• التحكم الكامل بجميع الرتب",
        "cmd_games": "🎮 **قسم الألعاب التفاعلية :**\n\n• `كت تويت` : أسئلة تفاعلية\n• `صراحة` : أسئلة جريئة\n• `اسئلة` : أسئلة ثقافية",
        "toggle_menu": "⚡ **أوامر التفعيل والتعطيل :**\n\n• أرسل في المجموعة : `تفعيل`\n• لإيقاف البوت أرسل : `تعطيل`"
    }

    if data == "back_main":
        await send_or_edit_menu(cid, query.message.id, True)
    elif data == "locks_menu":
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        await send_or_edit_locks(cid, query.message.id)
    elif data.startswith("toggle_"):
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        key = data.replace("toggle_", "")
        new_state = toggle_lock(cid, key)
        await query.answer("🔴 تم القفل بنجاح" if new_state else "🟢 تم الفتح بنجاح")
        await send_or_edit_locks(cid, query.message.id)
    elif data in menus:
        await query.message.edit_text(menus[data], reply_markup=back_btn)
