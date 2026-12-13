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
    if is_group_active(message.chat.id):
        return await message.reply("• المجموعة مفعّلة من قبل في سورس العرّاب 🦅")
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
        "• تفضل إليك أوامر البوت الرئيسية :\n"
        "• اختر ما الذي تريد عرضه؟\n\n"
        "• قناة السورس والتحديثات ⚡",
        reply_markup=main_commands_kb()
    )

@Client.on_message(filters.group & filters.text & filters.regex(r"^(بوت|البوت)$"))
async def bot_call(client, message):
    replies = [
        "يَآبَعِدِ روُحِ مصنع سورس العرّاب 🦅🖤",
        "عيوني إلك، اكتب ( الاوامر ) وتدلل ✨",
        "موجود يا غالي، تحت أمرك 🦅"
    ]
    await message.reply(random.choice(replies))

@Client.on_message(filters.group & filters.reply & filters.text & filters.regex(r"^(طرد|حظر|كتم|الغاء الكتم|فك الحظر|تقييد|الغاء التقييد)$"))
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
        elif cmd in ["كتم", "تقييد"]:
            await client.restrict_chat_member(message.chat.id, target.id, ChatPermissions())
            await message.reply(f"• تم {cmd} العضو {target.mention} بنجاح.")
        elif cmd in ["الغاء الكتم", "فك الحظر", "الغاء التقييد"]:
            await client.unban_chat_member(message.chat.id, target.id)
            await message.reply(f"• تم إلغاء العقوبة عن {target.mention} بنجاح.")
    except Exception:
        await message.reply("• تأكد من منحي كافة صلاحيات الإشراف في المجموعة.")
@Client.on_message(filters.group & filters.text & filters.regex(r"^(ايدي|نقاطي|رصيدي|راتب|بخشيش|كت تويت|صراحة|زواج|طلاق|نسبة الحب|نسبة الجمال)$"))
async def fun_and_bank_cmds(client, message):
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
            f"• رصيدك : **{pts}** دينار/نقطة"
        )
    elif cmd in ["نقاطي", "رصيدي"]:
        await message.reply(f"💰 رصيدك الحالي في البنك هو : **{get_points(user.id)}** دينار.")
    elif cmd == "راتب":
        bonus = random.randint(250, 750)
        total = add_points(user.id, bonus)
        await message.reply(f"💵 تم استلام راتبك : **+{bonus}** دينار\n• رصيدك الآن : **{total}**")
    elif cmd == "بخشيش":
        bonus = random.randint(50, 200)
        total = add_points(user.id, bonus)
        await message.reply(f"🎁 حصلت على بخشيش : **+{bonus}** دينار\n• رصيدك الآن : **{total}**")
    elif cmd == "كت تويت":
        qs = [
            "ما هو أكثر قرار غير حياتك للأفضل؟",
            "شخص تتمنى مقابلته اليوم؟",
            "لو رجع بك الزمن سنة للوراء، ماذا ستغير؟",
            "أجمل صفة تحبها في شخصيتك؟"
        ]
        await message.reply(f"🎯 **سؤال كت تويت:**\n\n• {random.choice(qs)}")
    elif cmd == "صراحة":
        qs = [
            "هل سبق وندمت على ثقتك بشخص؟",
            "ما هو أكبر سر تخفيه عن أقرب الناس إليك؟",
            "من هو الشخص الذي لا تستطيع رفض طلب له؟"
        ]
        await message.reply(f"🔥 **سؤال صراحة:**\n\n• {random.choice(qs)}")
    elif cmd == "نسبة الحب":
        await message.reply(f"❤️ نسبة التوافق والحب هي : **{random.randint(10, 100)}%**")
    elif cmd == "نسبة الجمال":
        await message.reply(f"✨ نسبة الجمال والجاذبية هي : **{random.randint(50, 100)}%**")
    elif cmd == "زواج":
        if not message.reply_to_message:
            return await message.reply("• رد على رسالة الشخص الذي تريد الزواج منه!")
        partner = message.reply_to_message.from_user
        await message.reply(f"💍 مبارك! تم عقد قران {user.mention} على {partner.mention} برعاية سورس العرّاب 🦅")
    elif cmd == "طلاق":
        if not message.reply_to_message:
            return await message.reply("• رد على رسالة الشخص لتأكيد الطلاق!")
        partner = message.reply_to_message.from_user
        await message.reply(f"💔 تم الطلاق رسمياً بين {user.mention} و {partner.mention}.")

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

    menus = {
        "cmd_m1": "🛡️ **م1 — أوامر الحماية:**\n\n• `تفعيل` / `تعطيل`\n• `طرد` / `حظر` / `فك الحظر` (بالرد)\n• `كتم` / `الغاء الكتم` (بالرد)\n• `تقييد` / `الغاء التقييد` (بالرد)",
        "cmd_m2": "👮 **م2 — أوامر الأدمنية:**\n\n• `رفع ادمن` / `تنزيل ادمن` (بالرد)\n• `كتم` / `طرد` / `تثبيت` / `الغاء التثبيت`\n• `مسح` (بالرد لحذف الرسالة)",
        "cmd_m3": "🎖️ **م3 — أوامر المدراء:**\n\n• `رفع مدير` / `تنزيل مدير` (بالرد)\n• `قفل الكل` / `فتح الكل`\n• `الادمنيه` / `المدراء`",
        "cmd_m4": "👑 **م4 — أوامر المنشئين:**\n\n• `رفع منشئ` / `تنزيل منشئ` (بالرد)\n• `تعيين الترحيب` / `حذف الترحيب`\n• `تعيين القوانين`",
        "cmd_m5": "💎 **م5 — أوامر المالكين:**\n\n• `رفع مالك` / `تنزيل مالك` (بالرد)\n• `نقل الملكية` / `مسح الكل`\n• `تفعيل القفل التلقائي`",
        "cmd_m6": "🎭 **م6 — أوامر التحشيش:**\n\n• `زواج` / `طلاق` (بالرد)\n• `نسبة الحب` / `نسبة الجمال`\n• `كشف` (بالرد)",
        "cmd_m7": "🎪 **م7 — أوامر التسلية:**\n\n• `ايدي` : عرض بطاقتك\n• `بوت` : التفاعل مع البوت\n• `غنيلي` / `نكتة` / `حكمة`",
        "cmd_m8": "💰 **م8 — أوامر البنك:**\n\n• `راتب` : استلام راتبك\n• `بخشيش` : مكافأة سريعة\n• `رصيدي` / `نقاطي` : معرفة رصيدك",
        "cmd_m9": "🧹 **م9 — أوامر التنظيف:**\n\n• `مسح` (بالرد)\n• `تنظيف المحظورين`\n• `تنظيف المكتومين`",
        "cmd_m10": f"🛡️ **م10 — الإضافية ودرع الأمان (حصري):**\n\n• فحص وحذف روابط التصيد والاختراق تلقائياً.\n• إشراف مباشر من قناة الأمان : @{SECURITY_CHANNEL}",
        "cmd_m11": "🦅 **م11 — أوامر المطور الأساسي:**\n\n• `اذاعة` / `الاحصائيات`\n• `تفعيل الوضع المدفوع (VIP)`\n• `تحديث السورس`",
        "cmd_games": "🎮 **قسم الألعاب التفاعلية:**\n\n• `كت تويت` : أسئلة تفاعلية\n• `صراحة` : أسئلة جريئة\n• `نسبة الحب` / `نسبة الجمال`",
        "toggle_menu": "⚡ **أوامر التفعيل والتعطيل:**\n\n• أرسل في المجموعة : `تفعيل`\n• لإيقاف البوت أرسل : `تعطيل`"
    }

    if data == "back_main":
        await query.message.edit_text(
            "• تفضل إليك أوامر البوت الرئيسية :\n"
            "• اختر ما الذي تريد عرضه؟\n\n"
            "• قناة السورس والتحديثات ⚡",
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
    elif data in menus:
        await query.message.edit_text(menus[data], reply_markup=back_kb())
