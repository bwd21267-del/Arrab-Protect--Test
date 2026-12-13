import random
from pyrogram import Client, filters
from pyrogram.types import ChatPermissions
from pyrogram.enums import ChatMemberStatus
from config import OWNER_ID, SOURCE_CHANNEL, SECURITY_CHANNEL
from database import is_group_active, set_group_active, get_lock, toggle_lock, add_points, get_points
from keyboards import main_commands_kb, locks_kb, back_kb

async def is_admin(client, chat_id, user_id):
    if user_id == OWNER_ID:
        return True
    try:
        member = await client.get_chat_member(chat_id, user_id)
        return member.status in [ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR]
    except Exception:
        return False

PHISHING_KEYWORDS = ["t.me/+", "session", "free-stars", "gift-claim", "ton-airdrop", "login-tg"]

@Client.on_message(filters.group & filters.text & filters.regex(r"^(تفعيل|تفعيل البوت)$"))
async def activate_group(client, message):
    if not await is_admin(client, message.chat.id, message.from_user.id):
        return await message.reply("• عذراً، هذا الأمر مخصص للمشرفين والمدراء فقط.")
    set_group_active(message.chat.id, True)
    await message.reply(
        f"🦅 **تم تفعيل المجموعة بنجاح في سورس العرّاب!**\n\n"
        f"• أرسل كلمة ( **الاوامر** ) لعرض لوحة التحكم الكاملة.\n"
        f"• قناة السورس : @{SOURCE_CHANNEL}"
    )

@Client.on_message(filters.group & filters.text & filters.regex(r"^(تعطيل|تعطيل البوت)$"))
async def deactivate_group(client, message):
    if not await is_admin(client, message.chat.id, message.from_user.id):
        return
    set_group_active(message.chat.id, False)
    await message.reply("• تم تعطيل البوت في هذه المجموعة بنجاح.")

@Client.on_message(filters.group & filters.text & filters.regex(r"^(الاوامر|الأوامر|اوامر)$"))
async def show_commands(client, message):
    if not is_group_active(message.chat.id):
        return await message.reply("• البوت غير مفعّل هنا، ارفع البوت مشرفاً ثم أرسل ( **تفعيل** ).")
    await message.reply(
        "🦅 **لوحة أوامر سورس العرّاب — AL ARRAB**\n\n"
        "• اختر القسم المطلوب من الأزرار التفاعلية بالأسفل:",
        reply_markup=main_commands_kb()
    )

@Client.on_message(filters.group & filters.reply & filters.text & filters.regex(r"^(طرد|حظر|كتم|الغاء الكتم|فك الحظر)$"))
async def moderation_cmds(client, message):
    if not is_group_active(message.chat.id):
        return
    if not await is_admin(client, message.chat.id, message.from_user.id):
        return await message.reply("• عذراً، هذا الأمر للمشرفين فقط.")
    target = message.reply_to_message.from_user
    if not target or await is_admin(client, message.chat.id, target.id):
        return await message.reply("• لا يمكن تنفيذ الإجراء على مشرف أو حساب غير صالح.")
    cmd = message.text.strip()
    try:
        if cmd in ["طرد", "حظر"]:
            await client.ban_chat_member(message.chat.id, target.id)
            if cmd == "طرد":
                await client.unban_chat_member(message.chat.id, target.id)
            await message.reply(f"• تم {cmd} العضو {target.mention} بنجاح.")
        elif cmd == "كتم":
            await client.restrict_chat_member(message.chat.id, target.id, ChatPermissions())
            await message.reply(f"• تم كتم العضو {target.mention} بنجاح.")
        elif cmd in ["الغاء الكتم", "فك الحظر"]:
            await client.unban_chat_member(message.chat.id, target.id)
            await message.reply(f"• تم إلغاء العقوبة عن {target.mention} بنجاح.")
    except Exception:
        await message.reply("• تأكد من منحي كافة صلاحيات الإشراف في المجموعة.")

@Client.on_message(filters.group & filters.text & filters.regex(r"^(ايدي|نقاطي|كت تويت|زواج|نسبة الحب)$"))
async def fun_cmds(client, message):
    if not is_group_active(message.chat.id):
        return
    cmd = message.text.strip()
    user = message.from_user
    if cmd == "ايدي":
        pts = get_points(user.id)
        await message.reply(
            f"🦅 **بطاقة العضو — سورس العرّاب**\n\n"
            f"• الاسم : {user.mention}\n"
            f"• الآيدي : `{user.id}`\n"
            f"• نقاطك : **{pts}** نقطة"
        )
    elif cmd == "نقاطي":
        await message.reply(f"• رصيد نقاطك الحالي هو : **{get_points(user.id)}** نقطة.")
    elif cmd == "كت تويت":
        qs = [
            "ما هو أكثر قرار غير حياتك للأفضل؟",
            "شخص تتمنى مقابلته اليوم؟",
            "لو رجع بك الزمن سنة للوراء، ماذا ستغير؟",
            "أجمل صفة تحبها في شخصيتك؟"
        ]
        await message.reply(f"🎯 **سؤال كت تويت:**\n\n• {random.choice(qs)}")
    elif cmd == "نسبة الحب":
        pct = random.randint(10, 100)
        await message.reply(f"❤️ نسبة التوافق والحب هي : **{pct}%**")
    elif cmd == "زواج":
        if not message.reply_to_message:
            return await message.reply("• رد على رسالة الشخص الذي تريد الزواج منه!")
        partner = message.reply_to_message.from_user
        await message.reply(f"💍 مبارك! تم عقد قران {user.mention} على {partner.mention} برعاية سورس العرّاب 🦅")

@Client.on_message(filters.group, group=1)
async def shield_and_locks(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    add_points(message.from_user.id, 1)
    if await is_admin(client, message.chat.id, message.from_user.id):
        return
    cid = message.chat.id
    text = message.text or message.caption or ""

    if any(k in text.lower() for k in PHISHING_KEYWORDS):
        await message.delete()
        return await message.reply(
            f"🛡️ **تنبيه درع الأمان — سورس العرّاب**\n"
            f"• تم حذف رابط مشبوه أرسله {message.from_user.mention} لحماية الأعضاء.\n"
            f"• قناة الأمان : @{SECURITY_CHANNEL}"
        )

    if get_lock(cid, "chat"):
        return await message.delete()
    if get_lock(cid, "links") and ("http://" in text or "https://" in text or "t.me/" in text):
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

@Client.on_callback_query()
async def callbacks_handler(client, query):
    cid = query.message.chat.id
    uid = query.from_user.id
    data = query.data

    if data == "back_main":
        await query.message.edit_text(
            "🦅 **لوحة أوامر سورس العرّاب — AL ARRAB**\n\n"
            "• اختر القسم المطلوب من الأزرار التفاعلية بالأسفل:",
            reply_markup=main_commands_kb()
        )
    elif data == "locks_menu":
        if not await is_admin(client, cid, uid):
            return await query.answer("• هذه القائمة للمشرفين والمدراء فقط!", show_alert=True)
        await query.message.edit_text(
            "🔐 **لوحة التحكم بالقفل والفتح الفوري**\n• اضغط على أي زر لتغيير حالته:",
            reply_markup=locks_kb(cid)
        )
    elif data.startswith("toggle_"):
        if not await is_admin(client, cid, uid):
            return await query.answer("• هذه القائمة للمشرفين والمدراء فقط!", show_alert=True)
        key = data.replace("toggle_", "")
        new_state = toggle_lock(cid, key)
        await query.answer("🔴 تم القفل بنجاح" if new_state else "🟢 تم الفتح بنجاح")
        await query.message.edit_reply_markup(reply_markup=locks_kb(cid))
    elif data == "cmd_m1":
        await query.message.edit_text(
            "🛡️ **م1 — أوامر الحماية والإدارة:**\n\n"
            "• `تفعيل` / `تعطيل` : تفعيل وإيقاف البوت\n"
            "• `طرد` / `حظر` / `كتم` (بالرد)\n"
            "• `فك الحظر` / `الغاء الكتم` (بالرد)",
            reply_markup=back_kb()
        )
    elif data == "cmd_m2":
        await query.message.edit_text(
            "⚙️ **م2 — أوامر الإدارة المتقدمة:**\n\n"
            "• تحكم كامل بالقفل والفتح من زر (القفل / الفتح)\n"
            "• منع الروابط، التوجيه، المعرفات، والوسائط",
            reply_markup=back_kb()
        )
    elif data == "cmd_m3":
        await query.message.edit_text(
            "🎮 **م3 — أوامر التسلية والألعاب:**\n\n"
            "• `ايدي` : عرض بطاقتك ونقاطك\n"
            "• `نقاطي` : معرفة رصيد نقاطك\n"
            "• `كت تويت` : أسئلة تفاعلية\n"
            "• `زواج` (بالرد) / `نسبة الحب`",
            reply_markup=back_kb()
        )
    elif data == "cmd_m4":
        await query.message.edit_text(
            f"🦅 **م4 — درع الأمان الرقمي (حصري لسورس العرّاب):**\n\n"
            f"• فحص وحذف روابط التصيد والاختراق تلقائياً.\n"
            f"• حماية المجموعات من الروابط الملغومة.\n"
            f"• إشراف مباشر من قناة الأمان : @{SECURITY_CHANNEL}",
            reply_markup=back_kb()
        )
    elif data == "games_menu":
        await query.answer("• اكتب في المجموعة: كت تويت، ايدي، نسبة الحب، أو زواج بالرد!", show_alert=True)
