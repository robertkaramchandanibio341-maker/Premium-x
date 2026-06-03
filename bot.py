from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging
import json
import os
import threading
import random
from datetime import datetime
from flask import Flask

# ========== FLASK APP (Render Health Check) ==========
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
USERS_FILE = "users.json"
BANNED_FILE = "banned.json"

# ========== STYLISH FONT FUNCTIONS ==========
def stylish_number(num):
    stylish_digits = ['𝟎', '𝟏', '𝟐', '𝟑', '𝟒', '𝟓', '𝟔', '𝟕', '𝟖', '𝟗']
    result = ''
    for digit in str(num):
        if digit.isdigit():
            result += stylish_digits[int(digit)]
        else:
            result += digit
    return result

def stylish_text(text):
    s_map = {
        'A': '𝐀', 'B': '𝐁', 'C': '𝐂', 'D': '𝐃', 'E': '𝐄', 'F': '𝐅', 'G': '𝐆',
        'H': '𝐇', 'I': '𝐈', 'J': '𝐉', 'K': '𝐊', 'L': '𝐋', 'M': '𝐌', 'N': '𝐍',
        'O': '𝐎', 'P': '𝐏', 'Q': '𝐐', 'R': '𝐑', 'S': '𝐒', 'T': '𝐓', 'U': '𝐔',
        'V': '𝐕', 'W': '𝐖', 'X': '𝐗', 'Y': '𝐘', 'Z': '𝐙',
        'a': '𝐚', 'b': '𝐛', 'c': '𝐜', 'd': '𝐝', 'e': '𝐞', 'f': '𝐟', 'g': '𝐠',
        'h': '𝐡', 'i': '𝐢', 'j': '𝐣', 'k': '𝐤', 'l': '𝐥', 'm': '𝐦', 'n': '𝐧',
        'o': '𝐨', 'p': '𝐩', 'q': '𝐪', 'r': '𝐫', 's': '𝐬', 't': '𝐭', 'u': '𝐮',
        'v': '𝐯', 'w': '𝐰', 'x': '𝐱', 'y': '𝐲', 'z': '𝐳'
    }
    result = ''
    for char in text:
        result += s_map.get(char, char)
    return result

def stylish_full(text):
    """Convert full text to stylish including numbers"""
    result = ''
    for char in text:
        if char.isdigit():
            result += stylish_number(char)
        elif char.isalpha():
            result += stylish_text(char)
        else:
            result += char
    return result

# ========== EMOJI LIST ==========
EMOJI_LIST = ["🥹", "😊", "😂", "🥰", "😎", "🔥", "💯", "👍", "🎉", "✨", "⭐", "❤️", "💎", "✅", "🔝", "💀", "🍂", "🥃", "🤝", "😭", "🙂", "😁", "👌", "💠", "📱"]

# ========== USER DATA MANAGEMENT ==========
def load_users():
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return {}

def save_users(users):
    try:
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
    except:
        pass

def load_banned():
    try:
        if os.path.exists(BANNED_FILE):
            with open(BANNED_FILE, 'r', encoding='utf-8') as f:
                return set(json.load(f))
    except:
        pass
    return set()

def save_banned(banned_set):
    try:
        with open(BANNED_FILE, 'w', encoding='utf-8') as f:
            json.dump(list(banned_set), f, ensure_ascii=False, indent=2)
    except:
        pass

def register_user(user_id, username, first_name):
    users = load_users()
    user_id_str = str(user_id)
    if user_id_str not in users:
        users[user_id_str] = {
            "id": user_id,
            "username": username,
            "name": first_name,
            "first_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        save_users(users)
        logger.info(f"New user registered: {user_id} (@{username})")

def is_banned(user_id):
    banned = load_banned()
    return str(user_id) in banned

# ========== OWNER PANEL COMMANDS ==========
async def owner_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied! Only bot owner can use this panel.")
        return
    
    users = load_users()
    banned = load_banned()
    total_users = len(users)
    banned_count = len(banned)
    
    msg = f"""🔐 *OWNER PANEL*

📊 *Statistics*
━━━━━━━━━━━━━━━━━━
• Total Users: `{total_users}`
• Banned Users: `{banned_count}`
• Active Users: `{total_users - banned_count}`
━━━━━━━━━━━━━━━━━━

👑 *Owner Commands*
• `/users` - List all users
• `/ban <user_id>` - Ban a user
• `/unban <user_id>` - Unban a user
• `/stats` - Show statistics
• `/owner` - Show this panel

━━━━━━━━━━━━━━━━━━
🤝 Developer: @iflexvenom"""
    
    await update.message.reply_text(msg, parse_mode="Markdown")

async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    
    users = load_users()
    if not users:
        await update.message.reply_text("📭 No users found.")
        return
    
    banned = load_banned()
    msg = "📋 *USER LIST*\n━━━━━━━━━━━━━━━━━━\n"
    for uid, data in users.items():
        status = "🚫 Banned" if uid in banned else "✅ Active"
        username = data.get("username", "No username")
        name = data.get("name", "Unknown")
        msg += f"🆔 `{uid}` | @{username} | {name} | {status}\n"
    
    msg += "\n━━━━━━━━━━━━━━━━━━\n🤝 Developer: @iflexvenom"
    
    if len(msg) > 4000:
        await update.message.reply_text(f"Total users: {len(users)}\nUse /stats for details")
    else:
        await update.message.reply_text(msg, parse_mode="Markdown")

async def ban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: `/ban USER_ID`", parse_mode="Markdown")
        return
    
    try:
        target_id = str(context.args[0])
        if int(target_id) == OWNER_ID:
            await update.message.reply_text("❌ Cannot ban the owner!")
            return
        
        banned = load_banned()
        banned.add(target_id)
        save_banned(banned)
        await update.message.reply_text(f"✅ User `{target_id}` has been banned.", parse_mode="Markdown")
    except ValueError:
        await update.message.reply_text("❌ Invalid User ID.")

async def unban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: `/unban USER_ID`", parse_mode="Markdown")
        return
    
    try:
        target_id = str(context.args[0])
        banned = load_banned()
        if target_id in banned:
            banned.remove(target_id)
            save_banned(banned)
            await update.message.reply_text(f"✅ User `{target_id}` has been unbanned.", parse_mode="Markdown")
        else:
            await update.message.reply_text(f"❌ User `{target_id}` is not banned.", parse_mode="Markdown")
    except ValueError:
        await update.message.reply_text("❌ Invalid User ID.")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied!")
        return
    
    users = load_users()
    banned = load_banned()
    msg = f"""📊 *BOT STATISTICS*
━━━━━━━━━━━━━━━━━━
• Total Users: `{len(users)}`
• Banned Users: `{len(banned)}`
• Active Users: `{len(users) - len(banned)}`
━━━━━━━━━━━━━━━━━━
🤝 Developer: @iflexvenom"""
    
    await update.message.reply_text(msg, parse_mode="Markdown")

# ========== EMOJI FORMATTER COMMAND ==========
async def emoji_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if is_banned(str(user_id)) and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned from using this bot.")
        return
    
    # Check if user provided text
    if not context.args:
        await update.message.reply_text("❌ Usage: `/emoji your text here`\n\nExample: `/emoji Hello how are you`", parse_mode="Markdown")
        return
    
    # Get the text
    text = ' '.join(context.args)
    
    # Pick a random emoji
    emoji = random.choice(EMOJI_LIST)
    
    # Convert text to stylish font
    stylish_msg = stylish_full(text)
    
    # Format: emoji + stylish text + emoji
    formatted = f"{emoji} {stylish_msg} {emoji}"
    
    await update.message.reply_text(formatted)

# ========== REGULAR COMMANDS ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username or "NoUsername"
    first_name = update.effective_user.first_name or "User"
    
    register_user(user_id, username, first_name)
    
    if is_banned(str(user_id)) and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned from using this bot.")
        return
    
    msg = f"""👋 *Welcome {stylish_full(first_name)}!*

🆔 Your ID: `{user_id}`

📌 *Commands:*
• `/emoji text` - Send text with emojis (stylish font)
• `/start` - Show this message
• `/about` - About bot

✨ *Example:* `/emoji Hello World`

━━━━━━━━━━━━━━━━━━
🤝 Developer: @iflexvenom"""
    
    await update.message.reply_text(msg, parse_mode="Markdown")

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🤖 *Emoji Formatter Bot*\n\n"
        f"Send `/emoji your text` to get stylish text with emojis.\n\n"
        f"✨ *Features:*\n"
        f"• Stylish fonts (𝐀 𝐁 𝐂)\n"
        f"• Stylish numbers (𝟎 𝟏 𝟐)\n"
        f"• Random emojis around text\n\n"
        f"👑 *Owner:* @iflexvenom\n"
        f"💡 *Source:* Custom built",
        parse_mode="Markdown"
    )

async def handle_unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if is_banned(str(user_id)) and user_id != OWNER_ID:
        await update.message.reply_text("🚫 You have been banned.")
        return
    
    await update.message.reply_text(
        f"❌ Unknown command.\n\n"
        f"Use `/start` to see available commands.\n"
        f"Use `/emoji your text` to format text with emojis.",
        parse_mode="Markdown"
    )

# ========== MAIN ==========
def main():
    # Load data
    load_users()
    load_banned()
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Owner commands
    application.add_handler(CommandHandler("owner", owner_panel))
    application.add_handler(CommandHandler("users", list_users))
    application.add_handler(CommandHandler("ban", ban_user))
    application.add_handler(CommandHandler("unban", unban_user))
    application.add_handler(CommandHandler("stats", stats_command))
    
    # User commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("about", about))
    application.add_handler(CommandHandler("emoji", emoji_command))
    
    # Unknown command handler
    application.add_handler(MessageHandler(filters.COMMAND, handle_unknown))
    
    print("=" * 50)
    print("🤖 BOT STARTED")
    print(f"👑 Owner ID: {OWNER_ID}")
    print("📱 Developer: @iflexvenom")
    print("=" * 50)
    
    # Start Flask in background thread (for Render)
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.start()
    
    # Start bot polling
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
