import random
import time
from pyrogram import Client, filters
from database import is_group_active, resolve_command, get_points, add_points, set_points, get_top_users

COOLDOWNS = {}

def check_cd(user_id, action, seconds):
    key = f"{user_id}_{action}"
    now = time.time()
    if key in COOLDOWNS and now - COOLDOWNS[key] < seconds:
        rem = int(seconds - (now - COOLDOWNS[key]))
        return rem
    COOLDOWNS[key] = now
    return 0

@Client.on_message(filters.group & filters.text, group=4)
async def bank_handler(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    user = message.from_user
    cmd = resolve_command(cid, message.text)

    if cmd in ["رصيدي", "نقاطي", "فلوسي"]:
        pts = get_points(uid)
        return await message.reply(f"💰 رصيدك الحالي في بنك سورس العرّاب : **{pts}** دينار.")

    if cmd == "راتب":
        rem = check_cd(uid, "salary", 600)
        if rem > 0:
            return await message.reply(f"⏳ يمكنك استلام راتبك القادم بعد **{rem}** ثانية.")
        bonus = random.randint(300, 900)
        total = add_points(uid, bonus)
        return await message.reply(f"💵 تم إيداع راتبك : **+{bonus}** دينار\n• رصيدك الآن : **{total}** دينار.")

    if cmd == "بخشيش":
        rem = check_cd(uid, "tip", 300)
        if rem > 0:
            return await message.reply(f"⏳ انتظر **{rem}** ثانية لطلب بخشيش جديد.")
        bonus = random.randint(50, 250)
        total = add_points(uid, bonus)
        return await message.reply(f"🎁 حصلت على بخشيش : **+{bonus}** دينار\n• رصيدك الآن : **{total}** دينار.")

    if cmd.startswith("استثمار "):
        try:
            amount = int(cmd.split()[1])
        except Exception:
            return await message.reply("• اكتب المبلغ بشكل صحيح، مثال : `استثمار 200`")
        bal = get_points(uid)
        if amount <= 0 or amount > bal:
            return await message.reply("• رصيدك غير كافٍ لإتمام هذا الاستثمار.")
        if random.choice([True, True, False]):
            profit = int(amount * random.uniform(0.3, 0.8))
            total = add_points(uid, profit)
            return await message.reply(f"📈 نجح الاستثمار! ربحت **+{profit}** دينار\n• رصيدك الآن : **{total}**")
        else:
            loss = int(amount * 0.5)
            set_points(uid, bal - loss)
            return await message.reply(f"📉 خسر السوق! خسرت **-{loss}** دينار\n• رصيدك الآن : **{bal - loss}**")

    if cmd.startswith("مضاربة "):
        try:
            amount = int(cmd.split()[1])
        except Exception:
            return await message.reply("• اكتب المبلغ بشكل صحيح، مثال : `مضاربة 150`")
        bal = get_points(uid)
        if amount <= 0 or amount > bal:
            return await message.reply("• رصيدك غير كافٍ للمضاربة.")
        if random.choice([True, False]):
            total = add_points(uid, amount)
            return await message.reply(f"🔥 ضربة معلم! تضاعف مبلغك وربحت **+{amount}** دينار\n• رصيدك : **{total}**")
        else:
            set_points(uid, bal - amount)
            return await message.reply(f"💥 للأسف خسرت مبلغ المضاربة **-{amount}** دينار\n• رصيدك : **{bal - amount}**")

    if cmd == "سرقة" and message.reply_to_message and message.reply_to_message.from_user:
        target = message.reply_to_message.from_user
        if target.id == uid or target.is_bot:
            return await message.reply("• لا يمكنك سرقة نفسك أو البوتات!")
        rem = check_cd(uid, "steal", 600)
        if rem > 0:
            return await message.reply(f"🚓 الشرطة تراقبك! انتظر **{rem}** ثانية قبل السرقة مجدداً.")
        t_bal = get_points(target.id)
        if t_bal < 100:
            return await message.reply("• هذا العضو مفلس (رصيده أقل من 100 دينار)!")
        if random.choice([True, False]):
            stolen = random.randint(50, min(400, t_bal // 2))
            set_points(target.id, t_bal - stolen)
            my_total = add_points(uid, stolen)
            return await message.reply(f"🥷 تمت السرقة بنجاح! سرقت **{stolen}** دينار من {target.mention}\n• رصيدك : **{my_total}**")
        else:
            fine = 100
            my_bal = get_points(uid)
            set_points(uid, my_bal - fine)
            return await message.reply(f"🚨 ألقت الشرطة القبض عليك! دفعت غرامة **{fine}** دينار.")

    if cmd.startswith("تحويل ") and message.reply_to_message and message.reply_to_message.from_user:
        target = message.reply_to_message.from_user
        if target.id == uid or target.is_bot:
            return
        try:
            amount = int(cmd.split()[1])
        except Exception:
            return await message.reply("• رد على العضو واكتب المبلغ، مثال : `تحويل 500`")
        bal = get_points(uid)
        if amount <= 0 or amount > bal:
            return await message.reply("• رصيدك غير كافٍ للتحويل.")
        set_points(uid, bal - amount)
        t_total = add_points(target.id, amount)
        return await message.reply(f"💸 تم تحويل **{amount}** دينار إلى {target.mention} بنجاح!\n• رصيدك المتبقي : **{bal - amount}**")

    if cmd in ["التوب", "اغنى الاعضاء", "توب"]:
        top = get_top_users(10)
        if not top:
            return await message.reply("• قائمة الأغنياء فارغة حالياً.")
        lines = ["🏆 **قائمة أغنى 10 أعضاء في بنك سورس العرّاب :**\n"]
        for idx, (u_id, pts) in enumerate(top, 1):
            lines.append(f"{idx}. `{u_id}` — **{pts}** دينار")
        return await message.reply("\n".join(lines))
