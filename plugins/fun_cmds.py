import random
from pyrogram import Client, filters
from config import OWNER_ID, SOURCE_CHANNEL
from database import is_group_active, resolve_command, get_points, get_user_rank, RANK_NAMES

@Client.on_message(filters.group & filters.text, group=5)
async def fun_and_games_handler(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    user = message.from_user
    cmd = resolve_command(cid, message.text)

    if cmd in ["بوت", "البوت"]:
        replies = [
            "يَآبَعِدِ روُحِ مصنع سورس العرّاب 🦅🖤",
            "عيوني إلك، اكتب ( الاوامر ) وتدلل ✨",
            "موجود يا غالي، تحت أمرك 🦅"
        ]
        return await message.reply(random.choice(replies))

    if cmd in ["كيفك", "شلونك", "اخبارك"]:
        return await message.reply("هلا بعد دِكآت كلبي، بألف خير دامك بخير ❤️")

    if cmd in ["هلا", "اهلا", "مرحبا"]:
        return await message.reply(f"هلا ومية غلا بيك يا {user.mention} نورت المجموعة 🦅✨")

    if cmd in ["السلام عليكم", "سلام عليكم"]:
        return await message.reply(f"وعليكم السلام ورحمة الله وبركاته يا {user.mention} 🌹")

    if cmd == "ايدي":
        pts = get_points(uid)
        r_key = get_user_rank(cid, uid, OWNER_ID)
        return await message.reply(
            f"🦅 **بطاقة العضو — سورس العرّاب**\n\n"
            f"• الاسم : {user.mention}\n"
            f"• اليوزر : @{user.username if user.username else 'لا يوجد'}\n"
            f"• الآيدي : `{uid}`\n"
            f"• الرتبة : **{RANK_NAMES[r_key]}**\n"
            f"• الرصيد : **{pts}** دينار"
        )

    if cmd == "كشف" and message.reply_to_message and message.reply_to_message.from_user:
        t = message.reply_to_message.from_user
        pts = get_points(t.id)
        r_key = get_user_rank(cid, t.id, OWNER_ID)
        return await message.reply(
            f"🔍 **نتائج الكشف — سورس العرّاب**\n\n"
            f"• العضو : {t.mention}\n"
            f"• الآيدي : `{t.id}`\n"
            f"• رتبته : **{RANK_NAMES[r_key]}**\n"
            f"• رصيده : **{pts}** دينار"
        )

    if cmd == "زواج":
        if not message.reply_to_message or not message.reply_to_message.from_user:
            return await message.reply("• رد على رسالة الشخص الذي تريد الزواج منه!")
        partner = message.reply_to_message.from_user
        if partner.id == uid:
            return await message.reply("• ما يصير تتزوج نفسك يا غالي 😂")
        return await message.reply(f"💍 مبارك! تم عقد قران {user.mention} على {partner.mention} برعاية سورس العرّاب 🦅")

    if cmd == "طلاق":
        if not message.reply_to_message or not message.reply_to_message.from_user:
            return await message.reply("• رد على رسالة الشخص لتأكيد الطلاق!")
        partner = message.reply_to_message.from_user
        return await message.reply(f"💔 تم الطلاق رسمياً بين {user.mention} و {partner.mention}.")

    if cmd == "نسبة الحب":
        return await message.reply(f"❤️ نسبة التوافق والحب هي : **{random.randint(10, 100)}%**")

    if cmd == "نسبة الجمال":
        return await message.reply(f"✨ نسبة الجمال والجاذبية هي : **{random.randint(60, 100)}%**")

    if cmd == "نسبة الرجولة":
        return await message.reply(f"🦅 نسبة الهيبة والرجولة هي : **{random.randint(75, 100)}%**")

    if cmd == "كت تويت":
        qs = [
            "ما هو أكثر قرار غيّر حياتك للأفضل؟",
            "شخص تتمنى مقابلته اليوم؟",
            "لو رجع بك الزمن سنة للوراء، ماذا ستغير؟",
            "أجمل صفة تحبها في شخصيتك؟",
            "ما هو حلمك الأكبر الذي تسعى لتحقيقه الآن؟"
        ]
        return await message.reply(f"🎯 **سؤال كت تويت :**\n\n• {random.choice(qs)}")

    if cmd == "صراحة":
        qs = [
            "هل سبق وندمت على ثقتك بشخص؟",
            "ما هو أكبر سر تخفيه عن أقرب الناس إليك؟",
            "من هو الشخص الذي لا تستطيع رفض طلب له؟",
            "هل أنت راضٍ عن نفسك بنسبة 100%؟"
        ]
        return await message.reply(f"🔥 **سؤال صراحة :**\n\n• {random.choice(qs)}")

    if cmd == "اسئلة":
        qs = [
            "ما هي عاصمة سوريا؟ (دمشق)",
            "كم عدد أركان الإسلام؟ (خمسة)",
            "ما هو أسرع حيوان بري في العالم؟ (الفهد)",
            "من هو مخترع المصباح الكهربائي؟ (توماس إديسون)"
        ]
        return await message.reply(f"🧠 **سؤال ثقافي سريع :**\n\n• {random.choice(qs)}")

    if cmd == "نكتة":
        jokes = [
            "مرة واحد اشترى ساعة جديدة، لقاها واقفة جاب لها كرسي 😂",
            "واحد بخيل بنى بيت، عمل كل الحيطان زجاج عشان يشوف مين جاي وما يفتح الباب 😂",
            "محشش سألوه شو أصعب شي بالحياة؟ قال: إنك تحلق دقنك وإنت بتاكل علكة 😂"
        ]
        return await message.reply(f"😂 **نكتة عالطاير :**\n\n• {random.choice(jokes)}")

    if cmd == "حكمة":
        wisdoms = [
            "لا تثق بكل ما تراه، فحتى الملح يشبه السكر.",
            "الصمت في بعض المواقف هيبة لا يفهمها إلا العقلاء.",
            "من أراد القمة فعليه أن يتحمل مشقة الصعود."
        ]
        return await message.reply(f"📜 **حكمة اليوم :**\n\n• {random.choice(wisdoms)}")

    if cmd == "غنيلي":
        songs = [
            "🎶 يا مسافر وحدك وفايتني... ليه تبعد عني وتشغلني 🎶",
            "🎶 على بالي ولا انت داري باللي جرالي 🎶",
            "🎶 قدك المياس يا عمري... يا غصين البان كاليسر 🎶"
        ]
        return await message.reply(f"🎤 **طرب سورس العرّاب :**\n\n{random.choice(songs)}")
