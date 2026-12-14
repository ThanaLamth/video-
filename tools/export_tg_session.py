"""Run on the PC already logged in to Telegram (Ray Cee): prints a TG_SESSION_STRING for .env on the VM.
python export_tg_session.py [session_path]   (default C:\\Users\\admin\\Documents\\ai_staffing_setup)
Keep the string secret: it is full access to the Telegram account."""
import asyncio, os, re, sys
from telethon import TelegramClient
from telethon.sessions import StringSession

path = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\admin\Documents\ai_staffing_setup"
if os.environ.get("TG_API_ID"):
    api_id, api_hash = int(os.environ["TG_API_ID"]), os.environ["TG_API_HASH"]
else:
    src = open(r"C:\Users\admin\Documents\reply_andy.py", encoding="utf-8").read()
    api_id, api_hash = int(re.search(r"API_ID\s*=\s*(\d+)", src).group(1)), re.search(r'API_HASH\s*=\s*["\']([0-9a-f]+)', src).group(1)

async def main():
    async with TelegramClient(path, api_id, api_hash) as c:
        print("TG_API_ID=%d\nTG_API_HASH=%s\nTG_SESSION_STRING=%s" % (api_id, api_hash, StringSession.save(c.session)))

asyncio.run(main())