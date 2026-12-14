from pyrogram import Client, filters
from pyrogram.types import ChatPermissions
from config import OWNER_ID
from database import (
    is_group_active, get_user_rank, set_user_rank, get_rank_list,
    RANKS, RANK_NAMES, resolve_command
)

def rank_level(chat_id, user_id):
    r = get_user_rank(chat_id, user_id, OWNER_ID)
    return RANKS.get(r, 0), r

@Client.on_message(filters.group & filters.text, group=2)
async def admin_and_ranks_handler(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    cmd = resolve_command(cid, message.text)
    my_lvl, my_rank = rank_level(cid, uid)

    if cmd in ["رتبتي", "موقعي"]:
        return await message.reply(f"• رتبتك في المجموعة هي : **{RANK_NAMES[my_rank]}**")

    if cmd in ["المالكين", "المنشئين", "المدراء", "الادمنيه", "المميزين"]:
        map_list = {
            "المالكين": ("owner", "المالكين"),
            "المنشئين": ("creator", "المنشئين"),
            "المدراء": ("manager", "المدراء"),
            "الادمنيه": ("admin", "الأدمنية"),
            "المميزين": ("vip", "المميزين")
        }
        r_key, title = map_list[cmd]
        ids = get_rank_list(cid, r_key)
        if not ids:
            return await message.reply(f"• لا يوجد أي عضو في قائمة **{title}** حالياً.")
        lines = [f"📋 **قائمة {title} في المجموعة :**\n"]
        for idx, member_id in enumerate(ids, 1):
            lines.append(f"{idx}. `{member_id}`")
        return await message.reply("\n".join(lines))

    if not message.reply_to_message or not message.reply_to_message.from_user:
        return

    target = message.reply_to_message.from_user
    tid = target.id
    t_lvl, t_rank = rank_level(cid, tid)

    promote_map = {
        "رفع مالك": ("owner", 6),
        "رفع منشئ": ("creator", 5),
        "رفع مدير": ("manager", 4),
        "رفع ادمن": ("admin", 3),
        "رفع مميز": ("vip", 2)
    }
    if cmd in promote_map:
        new_rank, req_lvl = promote_map[cmd]
        if my_lvl < req_lvl:
            return await message.reply("• عذراً، صلاحيات رتبتك لا تسمح بتنفيذ هذا الرفع.")
        if t_lvl >= my_lvl and uid != OWNER_ID:
            return await message.reply("• لا يمكنك تعديل رتبة شخص مساوٍ لك أو أعلى منك.")
        set_user_rank(cid, tid, new_rank)
        return await message.reply(f"✅ تم رفع العضو {target.mention} إلى رتبة **{RANK_NAMES[new_rank]}** بنجاح.")

    demote_map = {
        "تنزيل مالك": ("owner", 6),
        "تنزيل منشئ": ("creator", 5),
        "تنزيل مدير": ("manager", 4),
        "تنزيل ادمن": ("admin", 3),
        "تنزيل مميز": ("vip", 2)
    }
    if cmd in demote_map:
        old_rank, req_lvl = demote_map[cmd]
        if my_lvl < req_lvl:
            return await message.reply("• عذراً، صلاحيات رتبتك لا تسمح بتنفيذ هذا التنزيل.")
        if t_lvl >= my_lvl and uid != OWNER_ID:
            return await message.reply("• لا يمكنك تنزيل رتبة شخص مساوٍ لك أو أعلى منك.")
        set_user_rank(cid, tid, "member")
        return await message.reply(f"⬇️ تم تنزيل العضو {target.mention} من رتبة **{RANK_NAMES[old_rank]}** إلى عضو.")

    if cmd == "تنزيل الكل":
        if my_lvl < 2:
            return await message.reply("• عذراً، هذا الأمر للإدارة فقط.")
        if t_lvl == 0:
            return await message.reply(f"• العضو {target.mention} هو عضو عادي أصلاً وليس لديه أي رتبة.")
        if t_lvl >= my_lvl and uid != OWNER_ID:
            return await message.reply("• لا يمكنك تنزيل رتب شخص مساوٍ لك أو أعلى منك!")
        set_user_rank(cid, tid, "member")
        return await message.reply(f"🔻 تم سحب جميع الرتب من {target.mention} وإعادته عضواً عادياً بنجاح.")

    mod_cmds = ["طرد", "حظر", "فك الحظر", "كتم", "الغاء الكتم", "تقييد", "الغاء التقييد", "تثبيت", "الغاء التثبيت", "مسح"]
    if cmd in mod_cmds:
        if my_lvl < 2:
            return await message.reply("• عذراً، هذا الأمر للأدمنية فما فوق فقط.")
        if cmd not in ["تثبيت", "الغاء التثبيت", "مسح", "فك الحظر", "الغاء الكتم", "الغاء التقييد"]:
            if t_lvl >= my_lvl and uid != OWNER_ID:
                return await message.reply("• لا يمكنك تنفيذ عقوبة على مشرف مساوٍ لك أو أعلى منك!")
        try:
            if cmd in ["طرد", "حظر"]:
                await client.ban_chat_member(cid, tid)
                if cmd == "طرد":
                    await client.unban_chat_member(cid, tid)
                await message.reply(f"• تم {cmd} العضو {target.mention} بنجاح.")
            elif cmd in ["كتم", "تقييد"]:
                await client.restrict_chat_member(cid, tid, ChatPermissions())
                await message.reply(f"• تم {cmd} العضو {target.mention} بنجاح.")
            elif cmd in ["الغاء الكتم", "فك الحظر", "الغاء التقييد"]:
                await client.unban_chat_member(cid, tid)
                await message.reply(f"• تم إلغاء العقوبة عن {target.mention} بنجاح.")
            elif cmd == "تثبيت":
                await message.reply_to_message.pin()
                await message.reply("📌 تم تثبيت الرسالة في المجموعة بنجاح.")
            elif cmd == "الغاء التثبيت":
                await message.reply_to_message.unpin()
                await message.reply("• تم إلغاء تثبيت الرسالة.")
            elif cmd == "مسح":
                await message.reply_to_message.delete()
                await message.delete()
        except Exception:
            await message.reply("• تأكد من منحي كافة صلاحيات الإشراف في المجموعة.")
