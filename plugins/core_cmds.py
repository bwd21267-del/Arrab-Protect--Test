from pyrogram import Client, filters
from pyrogram.enums import ChatMemberStatus
from config import OWNER_ID, SOURCE_DEV_ID, SOURCE_CHANNEL
from database import (
    is_group_active, set_group_active, get_user_rank, set_user_rank, RANKS,
    toggle_lock, toggle_feature, add_alias, remove_alias, get_aliases,
    clear_aliases, resolve_command, load_data
)
from gold_ui import (
    send_or_edit_menu, send_menu_section, send_or_edit_locks, send_or_edit_toggles
)

PENDING_ALIAS = {}

async def has_admin_power(client, chat_id, user_id):
    if user_id in [OWNER_ID, SOURCE_DEV_ID]:
        return True
    r = get_user_rank(chat_id, user_id, OWNER_ID, SOURCE_DEV_ID)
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
        if uid not in [OWNER_ID, SOURCE_DEV_ID]:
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

    if uid in [OWNER_ID, SOURCE_DEV_ID]:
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

@Client.on_callback_query(~filters.regex(r"^pv_"))
async def all_group_callbacks(client, query):
    cid = query.message.chat.id
    uid = query.from_user.id
    data = query.data

    if data == "back_main":
        await send_or_edit_menu(cid, query.message.id, True)
    elif data == "locks_menu" or data == "locks_p1":
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        await send_or_edit_locks(cid, query.message.id, page=1)
    elif data == "locks_p2":
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        await send_or_edit_locks(cid, query.message.id, page=2)
    elif data.startswith("lk_"):
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        parts = data.split("_", 2)
        page = int(parts[1])
        key = parts[2]
        new_st = toggle_lock(cid, key)
        await query.answer("🔴 تم القفل بنجاح" if new_st else "🟢 تم الفتح بنجاح")
        await send_or_edit_locks(cid, query.message.id, page=page)
    elif data == "toggle_menu":
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        await send_or_edit_toggles(cid, query.message.id)
    elif data.startswith("tg_"):
        if not await has_admin_power(client, cid, uid):
            return await query.answer("• هذه القائمة للإدارة والمشرفين فقط!", show_alert=True)
        key = data.replace("tg_", "")
        new_st = toggle_feature(cid, key)
        await query.answer("🟢 تم التفعيل بنجاح" if new_st else "🔴 تم التعطيل بنجاح")
        await send_or_edit_toggles(cid, query.message.id)
    elif data.startswith("cmd_"):
        await send_menu_section(cid, query.message.id, data)
