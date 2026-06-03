from telegram import Update, ChatMember
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging
import re
import json
import os
import threading
from datetime import datetime
from flask import Flask

# ========== FLASK APP FOR HEALTH CHECK (Render Port Detect Ke Liye) ==========
flask_app = Flask(__name__)

@flask_app.route('/')
@flask_app.route('/health')
def health():
    return "✅ Bot is running!", 200

def run_flask():
    port = int(os.environ.get("PORT", 5000))
    flask_app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

# ========== LOGGING ==========
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ========== CONFIG ==========
BOT_TOKEN = "8339779869:AAE0vHas5cgHw5yRd9y8D-0wI1u1siD6EVk"
OWNER_ID = 8586849798
EMOJI_FILE = "emojis.json"
USERS_FILE = "users.json"

# ========== STYLISH FONT ==========
def stylish(text):
    s_map = {
        'A':'𝐀','B':'𝐁','C':'𝐂','D':'𝐃','E':'𝐄','F':'𝐅','G':'𝐆',
        'H':'𝐇','I':'𝐈','J':'𝐉','K':'𝐊','L':'𝐋','M':'𝐌','N':'𝐍',
        'O':'𝐎','P':'𝐏','Q':'𝐐','R':'𝐑','S':'𝐒','T':'𝐓','U':'𝐔',
        'V':'𝐕','W':'𝐖','X':'𝐗','Y':'𝐘','Z':'𝐙',
        'a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠',
        'h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧',
        'o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮',
        'v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳',
        '0':'𝟎','1':'𝟏','2':'𝟐','3':'𝟑','4':'𝟒','5':'𝟓','6':'𝟔','7':'𝟕','8':'𝟖','9':'𝟗'
    }
    return ''.join(s_map.get(c, c) for c in text)

def stylish_text(text):
    s_map = {
        'A':'𝐀','B':'𝐁','C':'𝐂','D':'𝐃','E':'𝐄','F':'𝐅','G':'𝐆',
        'H':'𝐇','I':'𝐈','J':'𝐉','K':'𝐊','L':'𝐋','M':'𝐌','N':'𝐍',
        'O':'𝐎','P':'𝐏','Q':'𝐐','R':'𝐑','S':'𝐒','T':'𝐓','U':'𝐔',
        'V':'𝐕','W':'𝐖','X':'𝐗','Y':'𝐘','Z':'𝐙',
        'a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠',
        'h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧',
        'o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮',
        'v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳'
    }
    result = ''
    for char in text:
        result += s_map.get(char, char)
    return result

def normal(text):
    return text

# ========== PREMIUM EMOJIS ==========
PREMIUM_EMOJIS = {
    "verified": {"id": "6147565374289220368", "fallback": "✅", "added_by": "system", "date": "2024-01-01"},
    "flex": {"id": "6147464060305676048", "fallback": "😎", "added_by": "system", "date": "2024-01-01"},
    "blue_verification": {"id": "6147524086768604985", "fallback": "💎", "added_by": "system", "date": "2024-01-01"},
    "frozen": {"id": "5449449325434266744", "fallback": "❄️", "added_by": "system", "date": "2024-01-01"},
    "crying": {"id": "6273840152980755328", "fallback": "😭", "added_by": "system", "date": "2024-01-01"},
    "smiling": {"id": "6276057176444246654", "fallback": "🙂", "added_by": "system", "date": "2024-01-01"},
    "seeing_up": {"id": "6273997026661241933", "fallback": "😋", "added_by": "system", "date": "2024-01-01"},
    "teeth": {"id": "6273726078649372769", "fallback": "😁", "added_by": "system", "date": "2024-01-01"},
    "done": {"id": "6274007313107915274", "fallback": "👍", "added_by": "system", "date": "2024-01-01"},
    "blue_badge": {"id": "5978776771623914876", "fallback": "🟫", "added_by": "system", "date": "2024-01-01"},
    "black_badge": {"id": "5978686323907628843", "fallback": "🔸", "added_by": "system", "date": "2024-01-01"},
    "busy_tag": {"id": "5852873584912896283", "fallback": "🟧", "added_by": "system", "date": "2024-01-01"},
    "instagram": {"id": "5895297528106061174", "fallback": "🌐", "added_by": "system", "date": "2024-01-01"},
    "telegram": {"id": "5895735846698487922", "fallback": "🌐", "added_by": "system", "date": "2024-01-01"},
    "whatsapp": {"id": "5895343514320899727", "fallback": "🌐", "added_by": "system", "date": "2024-01-01"},
    "india": {"id": "5913754823643107921", "fallback": "🇮🇳", "added_by": "system", "date": "2024-01-01"},
    "dollar": {"id": "5197434882321567830", "fallback": "💵", "added_by": "system", "date": "2024-01-01"},
    "top": {"id": "5463071033256848094", "fallback": "🔝", "added_by": "system", "date": "2024-01-01"},
    "bro": {"id": "5463256910851546817", "fallback": "🤝", "added_by": "system", "date": "2024-01-01"},
    "yes": {"id": "5463423955014529788", "fallback": "👌", "added_by": "system", "date": "2024-01-01"},
    "lock": {"id": "5465443379917629504", "fallback": "🔓", "added_by": "system", "date": "2024-01-01"},
    "good": {"id": "5465465194056525619", "fallback": "👍", "added_by": "system", "date": "2024-01-01"},
    "sigma": {"id": "6235620067942341623", "fallback": "🥃", "added_by": "system", "date": "2024-01-01"},
    "don": {"id": "6235717714023814969", "fallback": "🍂", "added_by": "system", "date": "2024-01-01"},
    "skills": {"id": "6235593671073339928", "fallback": "💀", "added_by": "system", "date": "2024-01-01"},
    "heart": {"id": "6147617184479711380", "fallback": "❤️‍🔥", "added_by": "system", "date": "2024-01-01"},
    "stars": {"id": "6235403472741603087", "fallback": "⭐", "added_by": "system", "date": "2024-01-01"},
    "github": {"id": "5346181118884331907", "fallback": "📱", "added_by": "system", "date": "2024-01-01"},
    "motion": {"id": "5971944878815317190", "fallback": "💠", "added_by": "system", "date": "2024-01-01"},
}

# ========== USER DATA ==========
user_data_store = {}
banned_users = set()

def save_emojis():
    try:
        with open(EMOJI_FILE, 'w', encoding='utf-8') as f:
            json.dump(PREMIUM_EMOJIS, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error saving emojis: {e}")

def load_emojis():
    global PREMIUM_EMOJIS
    try:
        if os.path.exists(EMOJI_FILE):
            with open(EMOJI_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                for key, value in loaded.items():
                    if key not in PREMIUM_EMOJIS:
                        PREMIUM_EMOJIS[key] = value
    except Exception as e:
        logger.error(f"Error loading emojis: {e}")

def save_users():
    try:
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(list(banned_users), f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error saving users: {e}")

def load_users():
    global banned_users
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                banned_users = set(loaded)
    except Exception as e:
        logger.error(f"Error loading users: {e}")

def get_emoji_html(name):
    if name in PREMIUM_EMOJIS:
        data = PREMIUM_EMOJIS[name]
        return f'<tg-emoji emoji-id="{data["id"]}">{data["fallback"]}</tg-emoji>'
    return ""

def format_with_emojis(text):
    return process_text_with_emojis(text)

def process_text_with_emojis(text):
    def replace_emoji(match):
        emoji_name = match.group(1).strip().lower()
        if emoji_name in PREMIUM_EMOJIS:
            data = PREMIUM_EMOJIS[emoji_name]
            return f'<tg-emoji emoji-id="{data["id"]}">{data["fallback"]}</tg-emoji>'
        return match.group(0)
    pattern = r"'([^']+)'"
    return re.sub(pattern, replace_emoji, text)

async def is_admin_in_channel(context, user_id, channel_username):
    try:
        chat = await context.bot.get_chat(chat_id=channel_username)
        chat_member = await context.bot.get_chat_member(chat_id=chat.id, user_id=user_id)
        return chat_member.status in [ChatMember.ADMINISTRATOR, ChatMember.OWNER]
    except Exception as e:
        logger.error(f"Error checking admin status: {e}")
        return False

# ========== OWNER PANEL COMMANDS ==========
async def owner_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied! Only bot owner can use this panel.")
        return
    
    all_users = set()
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_users.update(data)
    except:
        pass
    
    panel_msg = f"""{stylish('OWNER PANEL')}

{stylish('📊 Bot Statistics')}
━━━━━━━━━━━━━━━━━━
{stylish('Total Users:')} {len(all_users)}
{stylish('Banned Users:')} {len(banned_users)}
{stylish('Active Users:')} {len(all_users) - len(banned_users)}
{stylish('Total Emojis:')} {len(PREMIUM_EMOJIS)}
━━━━━━━━━━━━━━━━━━

{stylish('🔧 Owner Commands')}
• /users - {stylish('List all users')}
• /ban USER_ID - {stylish('Ban a user')}
• /unban USER_ID - {stylish('Unban a user')}
• /stats - {stylish('Show bot statistics')}

━━━━━━━━━━━━━━━━━━
🤝 Developer: @iflexvenom"""
    
    await update.message.reply_text(panel_msg, parse_mode="HTML")

async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    
    all_users = set()
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_users.update(data)
    except:
        pass
    
    if not all_users:
        await update.message.reply_text("📭 No users found.")
        return
    
    user_list = f"{stylish('📋 USER LIST')}\n━━━━━━━━━━━━━━━━━━\n"
    for uid in sorted(all_users):
        status = "🚫 Banned" if uid in banned_users else "✅ Active"
        user_list += f"🆔 {uid} | {status}\n"
    user_list += f"\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    
    await update.message.reply_text(user_list, parse_mode="HTML")

async def ban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    if not context.args:
        await update.message.reply_text(f"{stylish('Usage:')} /ban USER_ID")
        return
    try:
        target_id = int(context.args[0])
        if target_id == OWNER_ID:
            await update.message.reply_text("❌ Cannot ban the owner!")
            return
        banned_users.add(target_id)
        save_users()
        await update.message.reply_text(f"✅ User {target_id} has been banned.")
    except ValueError:
        await update.message.reply_text("❌ Invalid User ID.")

async def unban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    if not context.args:
        await update.message.reply_text(f"{stylish('Usage:')} /unban USER_ID")
        return
    try:
        target_id = int(context.args[0])
        if target_id in banned_users:
            banned_users.remove(target_id)
            save_users()
            await update.message.reply_text(f"✅ User {target_id} has been unbanned.")
        else:
            await update.message.reply_text(f"❌ User {target_id} is not banned.")
    except ValueError:
        await update.message.reply_text("❌ Invalid User ID.")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    
    all_users = set()
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_users.update(data)
    except:
        pass
    
    stats_msg = f"""{stylish('📊 BOT STATISTICS')}
━━━━━━━━━━━━━━━━━━
{stylish('Total Users:')} {len(all_users)}
{stylish('Banned Users:')} {len(banned_users)}
{stylish('Active Users:')} {len(all_users) - len(banned_users)}
{stylish('Total Emojis:')} {len(PREMIUM_EMOJIS)}
━━━━━━━━━━━━━━━━━━
🤝 Developer: @iflexvenom"""
    
    await update.message.reply_text(stats_msg, parse_mode="HTML")

# ========== REGULAR COMMANDS ==========
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        existing_users = set()
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                existing_users = set(json.load(f))
        existing_users.add(user_id)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(list(existing_users), f, ensure_ascii=False, indent=2)
    except:
        pass
    
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned from using this bot.")
        return
    
    verified = get_emoji_html("verified")
    stars = get_emoji_html("stars")
    message = f"{verified} {stylish('Premium Emoji Broadcast Bot')} {stars}\n\n" + format_with_emojis(
        "'top' How to use 'done':\n"
        "1. Use /ads to see all emojis\n"
        "2. Use /myemojis to see your added emojis\n"
        "3. Use /broadcast to broadcast (Admin only)\n"
        "4. Use /addemoji to add new emoji\n"
        "5. Use /help for more info\n\n"
        "Example text: welcome to premium emoji bot 'verified'\n"
        "Replace 'verified' with any emoji name from /ads"
    ) + f"\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    await update.message.reply_text(message, parse_mode="HTML")

async def ads_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    emoji_list = []
    for name, data in PREMIUM_EMOJIS.items():
        emoji_html = get_emoji_html(name)
        added_by = data.get("added_by", "system")
        emoji_list.append(f"{emoji_html} {name} (by {added_by})")
    
    top = get_emoji_html("top")
    stars = get_emoji_html("stars")
    message = f"{top} {stylish('Available Premium Emojis')} ({len(PREMIUM_EMOJIS)}) {stars}\n\n" + \
              "\n".join(emoji_list) + \
              format_with_emojis(
                  "\n\n'good' Usage: Type emoji names in single quotes like 'emoji_name'\n\n"
                  "Example: Hello 'verified' 'stars' 'dollar'"
              ) + f"\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    await update.message.reply_text(message, parse_mode="HTML")

async def myemojis_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    user_name = update.effective_user.username or update.effective_user.first_name
    user_emojis = []
    for name, data in PREMIUM_EMOJIS.items():
        added_by = data.get("added_by", "")
        if added_by == user_name or (added_by.isdigit() and int(added_by) == user_id):
            emoji_html = get_emoji_html(name)
            date = data.get("date", "Unknown")
            user_emojis.append(f"{emoji_html} {name} (added: {date})")
    
    if user_emojis:
        top = get_emoji_html("top")
        stars = get_emoji_html("stars")
        message = f"{top} {stylish('Your Added Emojis')} ({len(user_emojis)}) {stars}\n\n" + \
                  "\n".join(user_emojis) + f"\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    else:
        message = format_with_emojis(
            "❌ You haven't added any emojis yet!\n\n"
            "'good' Use /addemoji to add your first emoji"
        ) + f"\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    await update.message.reply_text(message, parse_mode="HTML")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    verified = get_emoji_html("verified")
    message = f"{verified} {stylish('Help Guide')}\n\n" + format_with_emojis(
        "'stars' Commands 'top':\n"
        "• /start - Start the bot\n"
        "• /ads - Show ALL available emojis\n"
        "• /myemojis - Show emojis YOU added\n"
        "• /broadcast - Broadcast (Admin only)\n"
        "• /addemoji - Add new custom emoji\n"
        "• /help - Show this help\n\n"
        "'lock' Admin Requirement 'verified':\n"
        "• Must be admin in target channel\n"
        "• Bot must be admin in channel\n\n"
        "'good' Emoji Sharing 'heart':\n"
        "• Anyone can add emojis\n"
        "• Everyone can use added emojis"
    ) + f"\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    await update.message.reply_text(message, parse_mode="HTML")

async def addemoji_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    user_data_store[user_id] = {"step": "waiting_emoji_name", "user_name": update.effective_user.username or update.effective_user.first_name}
    plus = get_emoji_html("done")
    await update.message.reply_text(
        f"{plus} {stylish('Adding New Emoji')}\n\n" + format_with_emojis(
            "Step 1️⃣: Send the emoji name (no spaces, use underscore)\n"
            "Example: fire_emoji or cool_badge\n\n"
            "'stars' Everyone will see and use your emoji!"
        ),
        parse_mode="HTML"
    )

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    broadcast_emoji = get_emoji_html("telegram")
    await update.message.reply_text(
        f"{broadcast_emoji} {stylish('Broadcast Setup')} (Admin Only)\n\n" + format_with_emojis(
            "⚠️ You must be admin in target channel\n"
            "Step 1️⃣: Send the text you want to broadcast\n"
            "Include emoji names in single quotes like 'emoji_name'\n\n"
            "'top' Example 'done':\n"
            "Welcome to our premium channel 'verified' Get offers 'dollar' 'stars'"
        ),
        parse_mode="HTML"
    )
    user_data_store[user_id] = {"step": "waiting_text"}

# ========== MESSAGE HANDLER ==========
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    if user_id not in user_data_store:
        return
    
    step = user_data_store[user_id].get("step")
    
    if step == "waiting_emoji_name":
        emoji_name = update.message.text.strip().lower()
        if ' ' in emoji_name:
            await update.message.reply_text("❌ Emoji name cannot contain spaces. Use underscore (_). Send again:")
            return
        if emoji_name in PREMIUM_EMOJIS:
            await update.message.reply_text(f"❌ Emoji name '{emoji_name}' already exists! Choose another:")
            return
        user_data_store[user_id]["emoji_name"] = emoji_name
        user_data_store[user_id]["step"] = "waiting_emoji_data"
        await update.message.reply_text(
            f"✅ Emoji name: {emoji_name}\n\n"
            "Step 2️⃣: Now forward a message with custom emoji.\n"
            "Or send the emoji ID directly:"
        )
    elif step == "waiting_emoji_data":
        emoji_name = user_data_store[user_id]["emoji_name"]
        message_text = update.message.text or ""
        emoji_id = None
        fallback_text = None
        
        if update.message.forward_from_message_id:
            lines = message_text.split('\n')
            for i, line in enumerate(lines):
                line = line.strip()
                if "Custom Emoji ID:" in line:
                    parts = line.split("Custom Emoji ID:")
                    if len(parts) > 1:
                        emoji_id = parts[1].strip()
                        break
        
        if not emoji_id:
            if message_text.isdigit():
                emoji_id = message_text
                fallback_text = "❓"
            else:
                match = re.search(r'(\d{10,})', message_text)
                if match:
                    emoji_id = match.group(1)
                    fallback_text = "❓"
        
        if emoji_id:
            if not fallback_text:
                await update.message.reply_text(f"✅ Emoji ID: {emoji_id}\n\nPlease send fallback emoji character:")
                user_data_store[user_id]["emoji_id"] = emoji_id
                user_data_store[user_id]["step"] = "waiting_fallback"
                return
            
            user_name = user_data_store[user_id].get("user_name", str(user_id))
            PREMIUM_EMOJIS[emoji_name] = {
                "id": emoji_id,
                "fallback": fallback_text,
                "added_by": user_name,
                "date": datetime.now().strftime("%Y-%m-%d")
            }
            save_emojis()
            del user_data_store[user_id]
            await update.message.reply_text(
                f"✅ Emoji '{emoji_name}' added successfully!\n\n"
                f"Everyone can now use '{emoji_name}' emoji!\n"
                f"Check /ads to see all emojis\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
            )
        else:
            await update.message.reply_text("❌ Could not extract emoji ID! Send custom emoji ID or forward message with custom emoji.")
    
    elif step == "waiting_fallback":
        fallback_text = update.message.text.strip()
        emoji_name = user_data_store[user_id]["emoji_name"]
        emoji_id = user_data_store[user_id]["emoji_id"]
        user_name = user_data_store[user_id].get("user_name", str(user_id))
        
        PREMIUM_EMOJIS[emoji_name] = {
            "id": emoji_id,
            "fallback": fallback_text,
            "added_by": user_name,
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        save_emojis()
        del user_data_store[user_id]
        await update.message.reply_text(
            f"✅ Emoji '{emoji_name}' added successfully!\n\n"
            f"Everyone can now use '{emoji_name}' emoji!\n"
            f"Check /ads to see all emojis\n\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
        )
    
    elif step == "waiting_text":
        text = update.message.text
        user_data_store[user_id]["text"] = text
        user_data_store[user_id]["step"] = "waiting_channel"
        preview_text = format_with_emojis(text)
        try:
            preview_msg = await context.bot.send_message(chat_id=update.effective_chat.id, text=preview_text, parse_mode="HTML")
            user_data_store[user_id]["preview_msg_id"] = preview_msg.message_id
            await update.message.reply_text(
                "✅ Text received!\n\n"
                "Above is how it will look ↑\n\n"
                "Step 2️⃣: Now send the channel username (with @)\n"
                "Example: @yourchannel\n\n"
                "⚠️ You must be admin in that channel"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}\nMake sure emoji names are correct.")
            del user_data_store[user_id]
    
    elif step == "waiting_channel":
        channel = update.message.text.strip()
        if not channel.startswith("@"):
            await update.message.reply_text("❌ Please send channel username starting with @")
            return
        is_admin = await is_admin_in_channel(context, user_id, channel)
        if not is_admin:
            await update.message.reply_text(f"❌ You are not an admin in {channel}\nBroadcast cancelled.")
            del user_data_store[user_id]
            return
        user_data_store[user_id]["channel"] = channel
        user_data_store[user_id]["step"] = "confirm"
        await update.message.reply_text(f"✅ Admin Verified!\n\n📢 Channel: {channel}\n\n✅ Send CONFIRM to broadcast\n❌ Send CANCEL to abort")
    
    elif step == "confirm":
        response = update.message.text.upper()
        if response == "CONFIRM":
            try:
                channel = user_data_store[user_id]["channel"]
                preview_msg_id = user_data_store[user_id].get("preview_msg_id")
                chat_id = update.effective_chat.id
                await context.bot.forward_message(chat_id=channel, from_chat_id=chat_id, message_id=preview_msg_id, disable_notification=True)
                await update.message.reply_text(f"✅ Broadcast successful!\n\n📢 Sent to: {channel}")
            except Exception as e:
                await update.message.reply_text(f"❌ Error: {str(e)}\nMake sure bot is admin in channel.")
            del user_data_store[user_id]
        elif response == "CANCEL":
            del user_data_store[user_id]
            await update.message.reply_text("❌ Broadcast cancelled")
        else:
            await update.message.reply_text("Please send CONFIRM or CANCEL")

# ========== MAIN ==========
def main():
    load_emojis()
    load_users()
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Owner panel commands
    application.add_handler(CommandHandler("owner", owner_panel))
    application.add_handler(CommandHandler("users", list_users))
    application.add_handler(CommandHandler("ban", ban_user))
    application.add_handler(CommandHandler("unban", unban_user))
    application.add_handler(CommandHandler("stats", stats_command))
    
    # Regular commands
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("ads", ads_command))
    application.add_handler(CommandHandler("myemojis", myemojis_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("broadcast", broadcast_command))
    application.add_handler(CommandHandler("addemoji", addemoji_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 Bot is starting... Press Ctrl+C to stop.")
    print(f"👑 Owner ID: {OWNER_ID}")
    print("📱 Developer: @iflexvenom")
    
    # Start Flask in background thread
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.start()
    
    # Start bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()