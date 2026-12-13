import asyncio
import os
from aiohttp import web
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import API_ID, API_HASH, BOT_TOKEN, SOURCE_CHANNEL, UPDATES_CHANNEL, OWNER_USERNAME

app = Client(
    "ArrabProtectBot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    plugins=dict(root=".")
)

@app.on_message(filters.private & filters.command("start"))
async def start_private(client, message):
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🦅 قناة السورس", url=f"https://t.me/{SOURCE_CHANNEL}"),
            InlineKeyboardButton("📢 التحديثات", url=f"https://t.me/{UPDATES_CHANNEL}")
        ],
        [InlineKeyboardButton("👤 مطور السورس", url=f"https://t.me/{OWNER_USERNAME}")]
    ])
    await message.reply(
        f"🦅 **أهلاً بك في بوت الحماية — سورس العرّاب**\n\n"
        f"• أضف البوت إلى مجموعتك وارفعه مشرفاً بكامل الصلاحيات، ثم أرسل كلمة ( **تفعيل** ).\n"
        f"• جميع الحقوق محفوظة لـ @{SOURCE_CHANNEL}",
        reply_markup=kb
    )

async def web_server():
    async def handle(request):
        return web.Response(text="AL ARRAB SOURCE IS RUNNING!")
    server = web.Application()
    server.router.add_get("/", handle)
    runner = web.AppRunner(server)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await web_server()
    await app.start()
    print("Arrab Protect Bot Started Successfully!")
    await asyncio.Event().wait()

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
