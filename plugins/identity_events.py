import os
import random
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.enums import ChatMemberStatus
from config import OWNER_ID, SOURCE_DEV_ID, SOURCE_DEV_USER, SOURCE_CHANNEL, SECURITY_CHANNEL
from database import is_group_active, resolve_command

async def fetch_profile_card(client, user_id, fallback_user=None):
    try:
        chat = await client.get_chat(user_id)
        name = chat.first_name + (f" {chat.last_name}" if chat.last_name else "")
        username = f"@{chat.username}" if chat.username else (f"@{fallback_user}" if fallback_user else "لا يوجد")
        bio = chat.bio if chat.bio else "AL ARRAB DIGITAL SECURITY & PROTECTION 🦅"
        photo_path = None
        if chat.photo:
            photo_path = await client.download_media(chat.photo.big_file_id)
        return name, username, bio, photo_path
    except Exception:
        return "ABU ADAM", f"@{SOURCE_DEV_USER}", "AL ARRAB SOURCE FOUNDER 🦅", None

@Client.on_message(filters.group & filters.text, group=6)
async def identity_commands(client, message):
    if not is_group_active(message.chat.id) or not message.from_user:
        return
    cid = message.chat.id
    uid = message.from_user.id
    cmd = resolve_command(cid, message.text)

    if cmd in ["بوت", "البوت"]:
        if uid == SOURCE_DEV_ID:
            return await message.reply("هلا بمطور السورس الغالي (أبو آدم)، عيوني إلك وتحت أمرك 🦅🖤")
        if uid == OWNER_ID:
            return await message.reply("هلا مطوري الغالي، عيوني إلك وتحت أمرك 🦅🖤")
        replies = [
            "يَآبَعِدِ روُحِ مصنع سورس العرّاب 🦅🖤",
            "عيوني إلك، اكتب ( الاوامر ) وتدلل ✨",
            "موجود يا غالي، تحت أمرك 🦅"
        ]
        return await message.reply(random.choice(replies))

    if cmd in ["السورس", "سورس"]:
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🦅 سورس العرّاب - AL ARRAB", url=f"https://t.me{SOURCE_CHANNEL}")],
            [InlineKeyboardButton("🛡️ درع الأمان الرقمي", url=f"https://t.me{SECURITY_CHANNEL}")]
        ])
        caption = (
            "◈ **AL ARRAB SECURITY SOURCE**\n"
            "━━━━━━━━━━━━━━\n"
            "◈ **NEXT-GEN GROUP PROTECTION & DIGITAL SHIELD.**\n"
            "◈ **BUILT FOR SPEED, SECURITY & FULL CONTROL.**\n\n"
            f"🦅 **سورس العرّاب — @{SOURCE_CHANNEL}**"
        )
        try:
            ch = await client.get_chat(SOURCE_CHANNEL)
            if ch.photo:
                p = await client.download_media(ch.photo.big_file_id)
                await message.reply_photo(p, caption=caption, reply_markup=kb)
                if p and os.path.exists(p):
                    os.remove(p)
                return
        except Exception:
            pass
        return await message.reply(caption, reply_markup=kb)

    if cmd == "المطور":
        name, username, bio, photo_path = await fetch_profile_card(client, OWNER_ID)
        clean_u = username.replace("@", "")
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"👤 {name}", url=f"https://t.me{clean_u}" if clean_u != "لا يوجد" else f"https://t.me{SOURCE_CHANNEL}")],
            [InlineKeyboardButton("🛡️ أمانك الرقمي", url=f"https://t.me{SECURITY_CHANNEL}")]
        ])
        caption = (
            "◈ **BOT DEVELOPER PROFILE :**\n"
            "━━━━━━━━━━━━━━\n"
            f"✦ **Name :** {name}\n"
            f"✦ **User :** {username}\n"
            f"✦ **Bio :** {bio}\n"
            "━━━━━━━━━━━━━━\n"
            "◈ **Powered by AL ARRAB Source 🦅**"
        )
        if photo_path:
            await message.reply_photo(photo_path, caption=caption, reply_markup=kb)
            if os.path.exists(photo_path):
                os.remove(photo_path)
            return
        return await message.reply(caption, reply_markup=kb)

    if cmd == "مطور السورس":
        name, username, bio, photo_path = await fetch_profile_card(client, SOURCE_DEV_ID, SOURCE_DEV_USER)
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🦅 سورس العرّاب - AL ARRAB", url=f"https://t.me{SOURCE_CHANNEL}")],
            [InlineKeyboardButton(f"👑 {name}", url=f"https://t.me{SOURCE_DEV_USER}")]
        ])
        caption = (
            "◈ **AL ARRAB SOURCE FOUNDER :**\n"
            "━━━━━━━━━━━━━━\n"
            f"✦ **NAME :** {name}\n"
            f"✦ **USERNAME :** @{SOURCE_DEV_USER}\n"
            f"✦ **BIO :** {bio}\n"
            "━━━━━━━━━━━━━━\n"
            "🦅 **مؤسس ومطور سورس العرّاب الأساسي**"
        )
        if photo_path:
            await message.reply_photo(photo_path, caption=caption, reply_markup=kb)
            if os.path.exists(photo_path):
                os.remove(photo_path)
            return
        return await message.reply(caption, reply_markup=kb)

@Client.on_chat_member_updated(filters.group)
async def dev_join_announce(client, update):
    if not update.new_chat_member or not update.new_chat_member.user:
        return
    if update.new_chat_member.status not in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR]:
        return
    if update.old_chat_member and update.old_chat_member.status in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR]:
        return

    user = update.new_chat_member.user
    cid = update.chat.id
    if not is_group_active(cid):
        return

    if user.id == SOURCE_DEV_ID:
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(f"👑 {user.first_name}", url=f"https://t.me{SOURCE_DEV_USER}")]])
        await client.send_message(
            cid,
            f"🦅 ◈ **انضم مطور السورس الأساسي إلى المجموعة !**\n\n"
            f"◈ **هلا بيك مطور سورس العرّاب الغالي ، يُرجى من الجميع الترحيب به واحترامه .. 🖤🔥**\n\n"
            f"◈ : **{user.first_name}**",
            reply_markup=kb
        )
    elif user.id == OWNER_ID:
        url = f"https://t.me{user.username}" if user.username else f"https://t.me{SOURCE_CHANNEL}"
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(f"🦅 {user.first_name}", url=url)]])
        await client.send_message(
            cid,
            f"◈ **انضم مطور البوت إلى المجموعة ، 🦅**\n\n"
            f"◈ **يُرجى من الأعضاء والمشرفين احترامه .. 🖤**\n\n"
            f"◈ : **{user.first_name}**",
            reply_markup=kb
        )
