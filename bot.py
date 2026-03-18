import os, json, asyncio, logging
from telethon import TelegramClient, events, Button
from telethon.sessions import StringSession
from telethon.tl.functions.channels import JoinChannelRequest, LeaveChannelRequest
from telethon.tl.functions.messages import ImportChatInviteRequest
from telethon.tl.functions.account import UpdateStatusRequest
from telethon.errors import SessionPasswordNeededError

# --- [ MASTER CONFIG ] ---
API_ID = 39088914
API_HASH = '1d6dcd6f0574fdf5c75ed727f3ec87c8'
BOT_TOKEN = '8765274864:AAE3UeNaP8th0KN1Ngt_1qFpHVL0HnoJsac'
OWNER_ID = 8693131212 
SUDO_FILE = "sudoers.json"
DB_FILE = "titan_sessions.json"
ADMIN_ID_FILE = "admin_id.json"
WELCOME_PIC = "https://image2url.com/r2/default/images/1773574272048-fa1e8472-31b4-4ac3-a0e2-892510e51c71.png"

# --- [ PERMANENT DB HELPERS ] ---
def load_sudo():
    if not os.path.exists(SUDO_FILE): return [OWNER_ID]
    with open(SUDO_FILE, "r") as f: return json.load(f)

def save_sudo(data):
    with open(SUDO_FILE, "w") as f: json.dump(data, f, indent=4)

def load_db():
    if not os.path.exists(DB_FILE): return []
    with open(DB_FILE, "r") as f: return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f: json.dump(data, f, indent=4)

bot = TelegramClient('shooter_master', API_ID, API_HASH).start(bot_token=BOT_TOKEN)
STATE = {}; DATA_HOLDER = {}; TEMP_CLIENTS = {}

# --- [ UI DESIGN ] ---
def get_main_menu():
    return [
        [Button.inline("👤 ᴀᴅᴅ ɴᴇᴡ ɪᴅ", data="login"), Button.inline("📑 ɪᴅ ᴅᴀᴛᴀʙᴀsᴇ", data="list")],
        [Button.inline("🚀 sᴛᴀʀᴛ ᴊᴏɪɴᴇʀ", data="vc_join"), Button.inline("👑 sᴇᴛ ᴀᴅᴍɪɴ", data="set_admin")],
        [Button.inline("🧹 ᴘᴜʀɢᴇ ʟᴏɢs", data="clean"), Button.inline("🗑️ ғᴀᴄᴛᴏʀʏ ʀᴇsᴇᴛ", data="reset")],
        [Button.url("👨‍💻 ᴅᴇᴠᴇʟᴏᴘᴇʀ", "https://t.me/SHOOTER_BHAI")]
    ]

# --- [ ADMIN MANAGEMENT COMMANDS ] ---
@bot.on(events.NewMessage(pattern='/admin'))
async def add_admin(event):
    if event.sender_id != OWNER_ID: return
    try:
        new_id = int(event.text.split()[1])
        sudoers = load_sudo()
        if new_id not in sudoers:
            sudoers.append(new_id); save_sudo(sudoers)
            await event.reply(f"🎯 Sᴜᴄᴄᴇss: {new_id} is now a Permanent Admin!")
    except: await event.reply("❌ Usage: /admin ID")

@bot.on(events.NewMessage(pattern='/unadmin'))
async def del_admin(event):
    if event.sender_id != OWNER_ID: return
    try:
        target = int(event.text.split()[1])
        sudoers = load_sudo(); 
        if target in sudoers:
            sudoers.remove(target); save_sudo(sudoers)
            await event.reply(f"🚫 Removed: {target} no longer has admin access.")
    except: await event.reply("❌ Usage: /unadmin ID")

@bot.on(events.NewMessage(pattern='/start'))
async def start(event):
    if event.sender_id not in load_sudo(): return
    db = load_db()
    cap = (f"💠 ꜱʜᴏᴏᴛᴇʀ ᴛɪᴛᴀɴ ᴠ13.0 💠\n━━━━━━━━━━━━━━━━━━━━━\n"
           f"👑 ᴍᴀꜱᴛᴇʀ: @SHOOTER_BHAI\n"
           f"🔑 ᴀᴄᴛɪᴠᴇ ɪᴅꜱ: {len(db)} Units\n"
           f"🟢 ꜱᴛᴀᴛᴜꜱ: Permanent & Stabilized ✅")
    await bot.send_file(event.chat_id, WELCOME_PIC, caption=cap, buttons=get_main_menu())

@bot.on(events.CallbackQuery)
async def callback_handler(event):
    uid = event.sender_id
    if uid not in load_sudo(): return
    data = event.data.decode()
    await event.answer("⚡ Processor Active...")

    if data == "login":
        STATE[uid] = "input_phone"; await event.respond("📲 ᴇɴᴛᴇʀ ᴘʜᴏɴᴇ ɴᴜᴍʙᴇʀ (+91...):")
    elif data == "list":
        db = load_db(); res = "📑 ɪᴅ ᴅᴀᴛᴀʙᴀsᴇ:\n" + "\n".join([f"• {a['phone']}" for a in db])
        await event.respond(res if db else "⚠️ Database Empty!")
    elif data == "vc_join":
        STATE[uid] = "step_link"; await event.respond("🔗 sᴛᴇᴘ 𝟶𝟷: sᴇɴᴅ ᴛᴀʀɢᴇᴛ ʟɪɴᴋ! 🚀")

elif data == "set_admin":
        db = load_db(); btns = [[Button.inline(f"📱 {a['phone']}", data=f"mkadm_{a['phone']}")] for a in db]
        await event.respond("👑 Select M2M Admin ID:", buttons=btns)
    elif data.startswith("mkadm_"):
        phone = data.replace("mkadm_", ""); 
        with open(ADMIN_ID_FILE, "w") as f: json.dump({"phone": phone}, f)
        await event.respond(f"✅ {phone} set as Permanent Stay-Admin!")
    elif data == "clean":
        STATE.clear(); DATA_HOLDER.clear(); await event.respond("🧹 Logs Purged Successfully!")
    elif data == "reset":
        if uid != OWNER_ID: return await event.respond("❌ Only Aryan can reset!")
        if os.path.exists(DB_FILE): os.remove(DB_FILE); await event.respond("🗑️ Database Wiped!")

@bot.on(events.NewMessage)
async def message_handler(event):
    uid = event.sender_id
    if uid not in load_sudo() or event.text.startswith('/'): return
    
    # [ FIX: Link Recognition Flow ]
    if STATE.get(uid) == "step_link":
        DATA_HOLDER[uid] = {"link": event.text.strip()}
        STATE[uid] = "step_qty"
        await event.reply("🔢 sᴛᴇᴘ 𝟶𝟸:\nʜᴏᴡ ᴍᴀɴʏ ɪᴅs ᴛᴏ ᴅᴇᴘʟᴏʏ? 💥")

    elif STATE.get(uid) == "step_qty":
        DATA_HOLDER[uid]["qty"] = int(event.text.strip())
        STATE[uid] = "step_gap"
        await event.reply("⏱️ sᴛᴇᴘ 𝟶𝟹:\nsᴇᴛ ɢᴀᴘ (sᴇᴄᴏɴᴅs): ⚡")

    elif STATE.get(uid) == "step_gap":
        DATA_HOLDER[uid]["gap"] = int(event.text.strip())
        STATE[uid] = "step_timer"
        await event.reply("⌛ sᴛᴇᴘ 𝟶𝟺:\nsᴇᴛ ʟᴇᴀᴠᴇ ᴛɪᴍᴇʀ (sᴇᴄᴏɴᴅs): 🛡️")

    elif STATE.get(uid) == "step_timer":
        DATA_HOLDER[uid]["timer"] = int(event.text.strip())
        STATE[uid] = None
        d = DATA_HOLDER[uid]; m = await event.reply("⚙️ ᴅᴇᴘʟᴏʏɪɴɢ ᴇɴɢɪɴᴇ...")
        asyncio.create_task(run_task(load_db(), d['link'], d['qty'], d['gap'], d['timer'], m))

    # [ Login Flow ]
    elif STATE.get(uid) == "input_phone":
        phone = event.text.strip(); cl = TelegramClient(StringSession(), API_ID, API_HASH); await cl.connect()
        res = await cl.send_code_request(phone); TEMP_CLIENTS[uid] = {"cl": cl, "phone": phone, "hash": res.phone_code_hash}
        STATE[uid] = "input_otp"; await event.reply("📩 ᴇɴᴛᴇʀ ᴏᴛᴘ:")

    elif STATE.get(uid) == "input_otp":
        otp = event.text.strip().replace(" ", ""); data = TEMP_CLIENTS[uid]
        try:
            await data["cl"].sign_in(data["phone"], otp, phone_code_hash=data["hash"])
            db = load_db(); db.append({"phone": data["phone"], "string": data["cl"].session.save()}); save_db(db)
            await event.reply("✅ ɪᴅ ᴀᴅᴅᴇᴅ!"); STATE[uid] = None
        except SessionPasswordNeededError:
            STATE[uid] = "input_2fa"; await event.reply("🔒 ᴇɴᴛᴇʀ 𝟸ғᴀ:")

async def run_task(db, link, qty, gap, timer, msg):
    admin_phone = None
    if os.path.exists(ADMIN_ID_FILE):
        with open(ADMIN_ID_FILE, "r") as f: admin_phone = json.load(f).get("phone")
    
    done = 0
    for acc in db[:qty]:
        client = TelegramClient(StringSession(acc['string']), API_ID, API_HASH)
        try:
            await client.connect(); await client(UpdateStatusRequest(offline=False))
            if "+" in link or "joinchat/" in link:
                h = link.split('/')[-1].replace('+', ''); await client(ImportChatInviteRequest(h))
            else:
                t = await client.get_entity(link); await client(JoinChannelRequest(t))
            
            done += 1
            await msg.edit(f"🚀 sᴛᴀᴛᴜs: {done}/{qty} ᴅᴇᴘʟᴏʏᴇᴅ\n📱 ɪᴅ: {acc['phone']} ✅")
            
            if acc['phone'] != admin_phone:
                asyncio.create_task(leave_logic(client, link, timer))
            
            if done < qty: await asyncio.sleep(gap)
        except: await client.disconnect()
    await msg.edit("🏁 ᴍɪssɪᴏɴ ᴀᴄᴄᴏᴍᴘʟɪsʜᴇᴅ!")

async def leave_logic(client, link, timer):
    await asyncio.sleep(timer)
    try: await client(LeaveChannelRequest(await client.get_entity(link)))
    except: pass
    await client.disconnect()

async def keep_online():
    while True:
        db = load_db()
        for acc in db:
            cl = TelegramClient(StringSession(acc['string']), API_ID, API_HASH)
            try: await cl.connect(); await cl(UpdateStatusRequest(offline=False)); await cl.disconnect()
            except: pass
        await asyncio.sleep(300)

async def startup_notification():
    print("\n\033[1;32m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("\033[1;36m      sʜᴏᴏᴛᴇʀ ʙᴏᴛ ʟɪᴠᴇ ɴᴏᴡ 💀      ")
    print("\033[1;32m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m\n")
    try: await bot.send_message(OWNER_ID, "🔥 ꜱʜᴏᴏᴛᴇʀ ʙᴏᴛ ʟɪᴠᴇ ɴᴏᴡ 💀")
    except: pass

loop = asyncio.get_event_loop()
loop.create_task(startup_notification())
loop.create_task(keep_online())
bot.run_until_disconnected()