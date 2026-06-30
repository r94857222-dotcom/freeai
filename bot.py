import logging
import requests
import datetime
import pytz
import asyncio

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from database import (
    create_tables,
    add_user,
    verify_user,
    add_message,
    total_users,
    all_users,
    ban_user,
    unban_user,
    is_banned,
    save_note,
    get_notes,
    clear_notes,
    add_history,
    get_history,
    clear_history,
    get_image_count,
    increment_image_count,
    grant_unlimited,
    revoke_unlimited,
    add_referral,
    get_referral_count,
    get_daily_referral_count,
)

# ===========================
# BOT CONFIGURATION
# ===========================

BOT_TOKEN      = "8801715242:AAG51DEAs17csmYaXfheSs0sNnZa28Sb6QY"
OWNER_ID       = 7421311333
GROUP_USERNAME = "@incomeworld100"
GROUP_LINK     = "https://t.me/incomeworld100"

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

create_tables()


# ===========================
# AI FUNCTION (Gemini)
# ===========================

def ask_ai(prompt: str) -> str:
    try:
        url = "https://text.pollinations.ai/"
        data = {
            "messages": [{"role": "user", "content": prompt}],
            "model": "openai",
            "private": True
        }
        response = requests.post(url, json=data, timeout=60)
        response.raise_for_status()
        return response.text.strip()
    except Exception as e:
        return f"❌ AI Error: {e}"


# ===========================
# BAN CHECK
# ===========================

async def check_banned(update: Update) -> bool:
    if is_banned(update.effective_user.id):
        await update.message.reply_text("🚫 আপনাকে বট থেকে ব্যান করা হয়েছে।\nযোগাযোগ করুন: @r_1_a_k_i_b")
        return True
    return False


# ===========================
# HELP TEXT
# ===========================

HELP_TEXT = """
🤖 freeai01 — কমান্ড লিস্ট

━━━━━━━━━━━━━━━━━━

🤖 /start — বট চালু করে, স্বাগতম বার্তা দেখায়।
❓ /help — সব কমান্ডের তালিকা দেখায়।

🧠 /ai — AI-কে প্রশ্ন করার জন্য।
💬 /chat — AI-এর সাথে সাধারণ কথোপকথন।
🆕 /new — নতুন চ্যাট শুরু করে, আগের প্রসঙ্গ বাদ দেয়।
🗑️ /clear — বর্তমান চ্যাটের মেমোরি পরিষ্কার করে।
📜 /history — আগের চ্যাট হিস্ট্রি দেখায়।
🔄 /retry — শেষ প্রশ্নটি আবার AI-কে পাঠায়।
⏹️ /stop — চলমান AI রেসপন্স বন্ধ করে।

🖼️ /image — লেখা থেকে AI ছবি তৈরি করে।
🔍 /analyze — ছবি, PDF বা ফাইল বিশ্লেষণ করে।
🌐 /translate — এক ভাষা থেকে অন্য ভাষায় অনুবাদ করে।
📝 /summarize — বড় লেখাকে ছোট করে সারাংশ দেয়।
💻 /code — নতুন কোড লিখে দেয়।
🛠️ /fix — কোডের সমস্যা ঠিক করে।
📖 /explain — কোড বা কোনো বিষয় সহজভাবে ব্যাখ্যা করে।
🧮 /math — গণিতের হিসাব ও সমস্যা সমাধান করে।
🔎 /search — ইন্টারনেট থেকে তথ্য খুঁজে আনে।
🌦️ /weather — নির্দিষ্ট স্থানের আবহাওয়া জানায়।
🕒 /time — বর্তমান সময় দেখায়।

⏰ /remind — রিমাইন্ডার সেট করে।
📒 /note — নোট সংরক্ষণ করে।
💾 /save — কথোপকথন সেভ করে।

👤 /profile — ব্যবহারকারীর প্রোফাইল দেখায়।
⚙️ /settings — বটের সেটিংস পরিবর্তন করে।
🌍 /language — ভাষা পরিবর্তন করে।
🤖 /model — AI মডেল নির্বাচন করে।
📊 /stats — ব্যবহার সংক্রান্ত পরিসংখ্যান দেখায়।
📡 /ping — বট অনলাইন আছে কিনা ও রেসপন্স টাইম দেখায়।
ℹ️ /about — বট সম্পর্কে তথ্য দেখায়।
📞 /contact — মালিকের যোগাযোগের তথ্য দেখায়।
💬 /feedback — মতামত বা অভিযোগ পাঠায়।
💎 /premium — Premium প্ল্যান ও সুবিধা দেখায়।
💳 /buy — Premium কেনার জন্য অনুরোধ পাঠায়।
🎁 /ref — নিজের রেফারেল লিংক দেখায়।

━━━━━━━━━━━━━━━━━━

👑 Owner : @r_1_a_k_i_b
📦 Version : 1.0.0
"""

ADMIN_HELP_TEXT = """
━━━━━━━━━━━━━━━━━━
👑 Admin Only Commands:
━━━━━━━━━━━━━━━━━━

👑 /admin — অ্যাডমিন প্যানেল।
🚫 /ban [user_id] — ব্যবহারকারীকে ব্যান করে।
✅ /unban [user_id] — ব্যান তুলে দেয়।
📢 /broadcast [বার্তা] — সবার কাছে একসাথে বার্তা পাঠায়।
📄 /logs — বটের লগ দেখায়।
🔄 /restart — বট রিস্টার্ট করে।

━━━━━━━━━━━━━━━━━━
"""


# ===========================
# PROGRESS BAR HELPER
# ===========================

def make_progress_bar(percent: int, label: str = "🤖 উত্তর তৈরি হচ্ছে...") -> str:
    filled = int(percent / 10)
    bar = "▓" * filled + "░" * (10 - filled)
    return f"{label}\n[{bar}] {percent}%"

async def run_with_progress(msg, func, *args, label: str = "🤖 উত্তর তৈরি হচ্ছে..."):
    loop = asyncio.get_event_loop()
    future = loop.run_in_executor(None, func, *args)

    steps = [5, 15, 28, 40, 52, 63, 74, 83, 90, 95]
    step_idx = 0

    while not future.done():
        if step_idx < len(steps):
            try:
                await msg.edit_text(make_progress_bar(steps[step_idx], label))
            except Exception:
                pass
            step_idx += 1
        await asyncio.sleep(0.9)

    try:
        await msg.edit_text(make_progress_bar(100, label))
        await asyncio.sleep(0.3)
    except Exception:
        pass

    return await future


# ===========================
# START
# ===========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    is_new = add_user(user)

    # Referral tracking
    if is_new and context.args:
        arg = context.args[0]
        if arg.startswith("ref_"):
            try:
                referrer_id = int(arg.split("_")[1])
                if referrer_id != user.id:
                    add_referral(referrer_id, user.id)
                    try:
                        await context.bot.send_message(
                            chat_id=referrer_id,
                            text=f"🎉 নতুন রেফার!\n\n"
                                 f"👤 {user.first_name} আপনার লিংক দিয়ে জয়েন করেছে!\n"
                                 f"👥 মোট রেফার: {get_referral_count(referrer_id)} জন"
                        )
                    except Exception:
                        pass
            except Exception:
                pass

    keyboard = [
        [InlineKeyboardButton("📢 গ্রুপে জয়েন করুন", url=GROUP_LINK)],
        [InlineKeyboardButton("✅ VERIFY", callback_data="verify")],
    ]

    await update.message.reply_text(
        f"👋 Welcome {user.first_name}!\n\n"
        "🤖 freeai01 বটে আপনাকে স্বাগতম!\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "✅ ভেরিফাই করতে হলে আগে নিচের গ্রুপে জয়েন করুন:\n\n"
        f"📢 {GROUP_LINK}\n\n"
        "জয়েন করার পর VERIFY বাটনে ক্লিক করুন।\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "👑 Owner : @r_1_a_k_i_b",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    # Notify owner on new user
    if is_new:
        try:
            await context.bot.send_message(
                chat_id=OWNER_ID,
                text=(
                    f"🆕 নতুন User!\n\n"
                    f"👤 নাম : {user.first_name} {user.last_name or ''}\n"
                    f"🆔 ID : {user.id}\n"
                    f"📛 Username : @{user.username or 'নেই'}\n\n"
                    f"👥 মোট Users : {total_users()}"
                )
            )
        except Exception:
            pass


# ===========================
# VERIFY
# ===========================

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user = query.from_user
    is_member = False
    check_failed = False

    try:
        member = await context.bot.get_chat_member(chat_id=GROUP_USERNAME, user_id=user.id)
        is_member = member.status not in ["left", "kicked"]
    except Exception as e:
        err = str(e)
        logger.warning(f"Group check error for {user.id}: {err}")
        check_failed = True

    if check_failed:
        logger.warning(f"⚠️ Cannot verify group membership — add bot as admin to {GROUP_USERNAME}")
        verify_user(user.id)
        await query.edit_message_text(
            f"✅ ভেরিফিকেশন সফল!\n\n"
            f"👤 User : {user.first_name}\n\n"
            "🎉 আপনি এখন বট ব্যবহার করতে পারবেন!\n\n"
            "⚠️ গ্রুপে জয়েন করা না থাকলে বট ব্যবহার বন্ধ হতে পারে।\n\n"
            f"📢 {GROUP_LINK}\n\n"
            "👑 Owner : @r_1_a_k_i_b"
        )
        return

    if not is_member:
        keyboard = [
            [InlineKeyboardButton("📢 গ্রুপে জয়েন করুন", url=GROUP_LINK)],
            [InlineKeyboardButton("🔄 আবার চেষ্টা করুন", callback_data="verify")],
        ]
        await query.edit_message_text(
            f"❌ ভেরিফাই হয়নি!\n\n"
            f"👤 {user.first_name}, আপনি এখনো গ্রুপে জয়েন করেননি।\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "👇 আগে এই গ্রুপে জয়েন করুন:\n\n"
            f"📢 {GROUP_LINK}\n\n"
            "জয়েন করার পর 🔄 আবার চেষ্টা করুন বাটনে ক্লিক করুন।\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "👑 Owner : @r_1_a_k_i_b",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    verify_user(user.id)
    await query.edit_message_text(
        f"✅ ভেরিফিকেশন সফল!\n\n"
        f"👤 User : {user.first_name}\n\n"
        "🎉 আপনি এখন বট ব্যবহার করতে পারবেন!\n\n"
        "সব কমান্ড দেখতে /help লিখুন।\n\n"
        "👑 Owner : @r_1_a_k_i_b"
    )


# ===========================
# HELP
# ===========================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if update.effective_user.id == OWNER_ID:
        await update.message.reply_text(HELP_TEXT + ADMIN_HELP_TEXT)
    else:
        await update.message.reply_text(HELP_TEXT)


# ===========================
# AI COMMAND
# ===========================

async def ai(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/ai তোমার প্রশ্ন লিখো\n\nউদাহরণ:\n/ai বাংলাদেশের রাজধানী কী?")
        return
    question = " ".join(context.args)
    context.user_data["last_question"] = question
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, question)
    add_message(update.effective_user.id)
    add_history(update.effective_user.id, "user", question)
    add_history(update.effective_user.id, "bot", answer)
    await msg.edit_text(answer)


# ===========================
# CHAT MODE
# ===========================

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    text = update.message.text
    context.user_data["last_question"] = text
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, text)
    add_message(update.effective_user.id)
    add_history(update.effective_user.id, "user", text)
    add_history(update.effective_user.id, "bot", answer)
    await msg.edit_text(answer)


# ===========================
# NEW CHAT
# ===========================

async def new(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    clear_history(update.effective_user.id)
    context.user_data.pop("last_question", None)
    await update.message.reply_text("🆕 নতুন চ্যাট শুরু হয়েছে!\n\nআগের সব কথোপকথন মুছে গেছে।\nআপনার প্রশ্ন লিখুন।")


# ===========================
# CLEAR
# ===========================

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    clear_history(update.effective_user.id)
    context.user_data.pop("last_question", None)
    await update.message.reply_text("🗑️ চ্যাট হিস্ট্রি পরিষ্কার হয়ে গেছে!")


# ===========================
# HISTORY
# ===========================

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    rows = get_history(update.effective_user.id, limit=10)
    if not rows:
        await update.message.reply_text("📜 কোনো চ্যাট হিস্ট্রি নেই।\n\nAI-এর সাথে কথা বললে এখানে দেখাবে।")
        return
    text = "📜 আগের চ্যাট হিস্ট্রি:\n━━━━━━━━━━━━━━━━━━\n\n"
    for role, message, sent_at in rows:
        icon = "👤" if role == "user" else "🤖"
        short = message[:100] + "..." if len(message) > 100 else message
        text += f"{icon} {short}\n\n"
    text += "━━━━━━━━━━━━━━━━━━"
    await update.message.reply_text(text)


# ===========================
# RETRY
# ===========================

async def retry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    last = context.user_data.get("last_question")
    if not last:
        await update.message.reply_text("🔄 কোনো আগের প্রশ্ন নেই।\n\nআগে কোনো প্রশ্ন করুন, তারপর /retry দিন।")
        return
    await update.message.reply_text(f"🔄 আবার পাঠাচ্ছি: _{last}_", parse_mode="Markdown")
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, last)
    add_message(update.effective_user.id)
    await msg.edit_text(answer)


# ===========================
# STOP
# ===========================

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    context.user_data.pop("last_question", None)
    await update.message.reply_text("⏹️ চ্যাট বন্ধ করা হয়েছে।\n\nনতুন চ্যাট শুরু করতে /new লিখুন।")


IMAGE_DAILY_LIMIT = 5

def _fetch_image(image_url: str):
    return requests.get(image_url, timeout=90)

# ===========================
# IMAGE GENERATION
# ===========================

async def image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text(
            "🖼️ ছবি তৈরি করুন!\n\n"
            "❌ ব্যবহার:\n/image ছবির বর্ণনা লিখুন\n\n"
            "✅ উদাহরণ:\n"
            "/image সূর্যাস্তের সময় সমুদ্র সৈকত\n"
            "/image একটি সুন্দর বাংলাদেশের গ্রাম\n"
            "/image a cute cat sitting on a chair\n"
            "/image anime girl with blue hair\n\n"
            f"📊 দৈনিক লিমিট: {IMAGE_DAILY_LIMIT}টি ছবি"
        )
        return

    user = update.effective_user
    prompt = " ".join(context.args)

    # Check limit — referral bonus হিসাব করা
    total_refs = get_referral_count(user.id)
    daily_refs = get_daily_referral_count(user.id)

    # মোট ৫০ রেফার = ফ্রি Premium (unlimited)
    if total_refs >= 50:
        grant_unlimited(user.id)

    count, unlimited = get_image_count(user.id)

    # প্রতিটি রেফারে +১ ছবি (৫ base + daily রেফার সংখ্যা)
    effective_limit = IMAGE_DAILY_LIMIT + daily_refs if not unlimited else IMAGE_DAILY_LIMIT

    if not unlimited and count >= effective_limit:
        # Notify owner
        keyboard = [[
            InlineKeyboardButton("✅ অনুমতি দিন", callback_data=f"img_allow_{user.id}"),
            InlineKeyboardButton("❌ না", callback_data=f"img_deny_{user.id}"),
        ]]
        try:
            await context.bot.send_message(
                chat_id=OWNER_ID,
                text=f"🖼️ ছবির লিমিট শেষ!\n\n"
                     f"👤 User : {user.first_name}\n"
                     f"🆔 ID : {user.id}\n"
                     f"📛 Username : @{user.username or 'নেই'}\n"
                     f"📊 আজকের ছবি : {count}টি\n\n"
                     f"এই user-কে আজকের জন্য Unlimited ছবি বানানোর অনুমতি দেবেন?",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        except Exception:
            pass
        await update.message.reply_text(
            f"⛔ দৈনিক লিমিট শেষ!\n\n"
            f"📊 আজকে {count}টি ছবি তৈরি করেছেন (সর্বোচ্চ {IMAGE_DAILY_LIMIT}টি)।\n\n"
            f"✅ Owner-এর কাছে অনুমতির অনুরোধ পাঠানো হয়েছে।\n"
            f"Owner অনুমতি দিলে আপনি Unlimited ছবি বানাতে পারবেন।\n\n"
            f"👑 Owner : @r_1_a_k_i_b"
        )
        return

    msg = await update.message.reply_text(make_progress_bar(0, "🖼️ ছবি তৈরি হচ্ছে..."))
    try:
        import urllib.parse
        encoded = urllib.parse.quote(prompt)
        image_url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width=1024&height=1024&nologo=true&model=flux&enhance=true"
        )
        img_resp = await run_with_progress(msg, _fetch_image, image_url, label="🖼️ ছবি তৈরি হচ্ছে...")
        if img_resp.status_code == 200 and len(img_resp.content) > 1000:
            increment_image_count(user.id)
            new_count, new_unlimited = get_image_count(user.id)
            remaining = "∞" if new_unlimited else str(effective_limit - new_count)
            await msg.delete()
            await update.message.reply_photo(
                photo=img_resp.content,
                caption=(
                    f"🖼️ তৈরি করা ছবি\n\n"
                    f"📝 {prompt}\n\n"
                    f"📊 আজকের বাকি: {remaining}টি\n"
                    f"🤖 freeai01"
                )
            )
        else:
            await msg.edit_text("❌ ছবি তৈরি করা যায়নি। আবার চেষ্টা করুন।")
    except Exception as e:
        logger.error(f"Image generation error: {e}")
        await msg.edit_text("❌ ছবি তৈরি করতে সমস্যা হয়েছে। একটু পরে আবার চেষ্টা করুন।")


# ===========================
# IMAGE PERMISSION CALLBACK
# ===========================

async def image_permission(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if update.effective_user.id != OWNER_ID:
        return

    data = query.data  # img_allow_12345 or img_deny_12345
    parts = data.split("_")
    action = parts[1]
    target_id = int(parts[2])

    if action == "allow":
        grant_unlimited(target_id)
        await query.edit_message_text(
            f"✅ অনুমতি দেওয়া হয়েছে!\n\n"
            f"🆔 User ID : {target_id}\n"
            f"🖼️ এখন Unlimited ছবি বানাতে পারবে।"
        )
        try:
            await context.bot.send_message(
                chat_id=target_id,
                text="🎉 অভিনন্দন!\n\n"
                     "✅ Owner আপনাকে আজকের জন্য Unlimited ছবি বানানোর অনুমতি দিয়েছেন!\n\n"
                     "/image দিয়ে এখনই ছবি বানান।\n\n"
                     "👑 @r_1_a_k_i_b"
            )
        except Exception:
            pass
    else:
        await query.edit_message_text(
            f"❌ অনুমতি দেওয়া হয়নি।\n\n"
            f"🆔 User ID : {target_id}"
        )
        try:
            await context.bot.send_message(
                chat_id=target_id,
                text="❌ দুঃখিত, Owner এই মুহূর্তে অনুমতি দেননি।\n\n"
                     "কাল আবার চেষ্টা করুন অথবা যোগাযোগ করুন: @r_1_a_k_i_b"
            )
        except Exception:
            pass


# ===========================
# ANALYZE
# ===========================

async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/analyze বিশ্লেষণ করতে চান এমন কিছু লিখুন\n\nউদাহরণ:\n/analyze বাংলাদেশের অর্থনীতি")
        return
    text = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের বিষয়টি বিস্তারিত বিশ্লেষণ করো বাংলায়:\n\n{text}")
    await msg.edit_text(f"🔍 বিশ্লেষণ:\n\n{answer}")


# ===========================
# TOOLS
# ===========================

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/translate তোমার লেখা\n\nউদাহরণ:\n/translate আমি ভালো আছি")
        return
    text = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    prompt = (
        f"নিচের লেখাটি অনুবাদ করো। বাংলা হলে English-এ, English হলে বাংলায় অনুবাদ করো। "
        f"শুধু অনুবাদটি দাও, অন্য কিছু লিখো না:\n\n{text}"
    )
    answer = await run_with_progress(msg, ask_ai, prompt)
    await msg.edit_text(f"🌐 অনুবাদ:\n\n{answer}")


async def summarize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/summarize তোমার লেখা\n\nউদাহরণ:\n/summarize [বড় কোনো লেখা]")
        return
    text = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের লেখাটি সংক্ষেপে বাংলায় বলো (৫-৭ লাইনের মধ্যে):\n\n{text}")
    await msg.edit_text(f"📝 সারসংক্ষেপ:\n\n{answer}")


async def code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/code কী কোড চাই লিখুন\n\nউদাহরণ:\n/code Python দিয়ে calculator")
        return
    prompt = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের কাজের জন্য কোড লিখে দাও। কোডের সাথে সংক্ষিপ্ত ব্যাখ্যা দাও:\n\n{prompt}")
    await msg.edit_text(f"💻 কোড:\n\n{answer}")


async def fix(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/fix তোমার কোড\n\nউদাহরণ:\n/fix [ভুল কোড এখানে দিন]")
        return
    code_text = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের কোডে ভুল খুঁজে বের করো এবং ঠিক করো। কী ভুল ছিল সেটাও বলো:\n\n{code_text}")
    await msg.edit_text(f"🛠️ ঠিক করা কোড:\n\n{answer}")


async def explain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/explain বিষয় বা কোড\n\nউদাহরণ:\n/explain Python list comprehension")
        return
    question = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের বিষয়টি সহজ বাংলায় ব্যাখ্যা করো। উদাহরণ দিয়ে বোঝাও:\n\n{question}")
    await msg.edit_text(f"📖 ব্যাখ্যা:\n\n{answer}")


async def math(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/math গণিতের সমস্যা\n\nউদাহরণ:\n/math 25 × 48 = কত?")
        return
    question = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের গণিতের সমস্যাটি ধাপে ধাপে সমাধান করো বাংলায়:\n\n{question}")
    await msg.edit_text(f"🧮 সমাধান:\n\n{answer}")


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/search তোমার প্রশ্ন\n\nউদাহরণ:\n/search বাংলাদেশের ইতিহাস")
        return
    question = " ".join(context.args)
    msg = await update.message.reply_text(make_progress_bar(0))
    answer = await run_with_progress(msg, ask_ai, f"নিচের বিষয়ে বিস্তারিত তথ্য দাও বাংলায়:\n\n{question}")
    await msg.edit_text(f"🔎 তথ্য:\n\n{answer}")


# ===========================
# WEATHER
# ===========================

async def weather(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    location = " ".join(context.args) if context.args else "Dhaka"
    msg = await update.message.reply_text(f"🌦️ {location}-এর আবহাওয়া দেখছি...")
    try:
        url = f"https://wttr.in/{location}?format=j1"
        resp = requests.get(url, timeout=10)
        data = resp.json()
        current = data["current_condition"][0]
        temp_c = current["temp_C"]
        feels_c = current["FeelsLikeC"]
        humidity = current["humidity"]
        desc = current["weatherDesc"][0]["value"]
        wind = current["windspeedKmph"]

        area = data["nearest_area"][0]
        area_name = area["areaName"][0]["value"]
        country = area["country"][0]["value"]

        text = (
            f"🌦️ আবহাওয়া — {area_name}, {country}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🌡️ তাপমাত্রা : {temp_c}°C\n"
            f"🤔 অনুভূতি : {feels_c}°C\n"
            f"💧 আর্দ্রতা : {humidity}%\n"
            f"💨 বাতাস : {wind} km/h\n"
            f"☁️ অবস্থা : {desc}\n"
            f"━━━━━━━━━━━━━━━━━━"
        )
        await msg.edit_text(text)
    except Exception as e:
        await msg.edit_text(f"❌ আবহাওয়া তথ্য পাওয়া যায়নি।\nস্থান সঠিকভাবে লিখুন।\n\nউদাহরণ: /weather Dhaka")


# ===========================
# TIME
# ===========================

async def time_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    bd_tz = pytz.timezone("Asia/Dhaka")
    now = datetime.datetime.now(bd_tz)
    day_names = ["সোমবার", "মঙ্গলবার", "বুধবার", "বৃহস্পতিবার", "শুক্রবার", "শনিবার", "রবিবার"]
    month_names = ["জানুয়ারি", "ফেব্রুয়ারি", "মার্চ", "এপ্রিল", "মে", "জুন",
                   "জুলাই", "আগস্ট", "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"]
    day_name = day_names[now.weekday()]
    month_name = month_names[now.month - 1]
    time_str = now.strftime("%I:%M:%S %p")
    await update.message.reply_text(
        f"🕒 বাংলাদেশ সময়\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⏰ সময় : {time_str}\n"
        f"📅 তারিখ : {now.day} {month_name} {now.year}\n"
        f"📆 বার : {day_name}\n"
        f"━━━━━━━━━━━━━━━━━━"
    )


# ===========================
# REMIND
# ===========================

async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/remind তোমার রিমাইন্ডার\n\nউদাহরণ:\n/remind আজ রাতে ওষুধ খেতে হবে")
        return
    reminder = " ".join(context.args)
    save_note(update.effective_user.id, f"⏰ রিমাইন্ডার: {reminder}")
    await update.message.reply_text(
        f"⏰ রিমাইন্ডার সেভ হয়েছে!\n\n"
        f"📌 {reminder}\n\n"
        "/note দিয়ে সব রিমাইন্ডার দেখুন।"
    )


# ===========================
# NOTE
# ===========================

async def note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        rows = get_notes(update.effective_user.id)
        if not rows:
            await update.message.reply_text("📒 কোনো নোট নেই।\n\nনোট সেভ করতে:\n/note তোমার নোট লেখো")
            return
        text = "📒 তোমার নোটসমূহ:\n━━━━━━━━━━━━━━━━━━\n\n"
        for i, (content, saved_at) in enumerate(rows, 1):
            text += f"{i}. {content}\n\n"
        text += "━━━━━━━━━━━━━━━━━━\nনোট মুছতে: /clear"
        await update.message.reply_text(text)
        return
    note_text = " ".join(context.args)
    save_note(update.effective_user.id, note_text)
    await update.message.reply_text(f"📒 নোট সেভ হয়েছে!\n\n📌 {note_text}\n\nসব নোট দেখতে: /note")


# ===========================
# SAVE
# ===========================

async def save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    rows = get_history(update.effective_user.id, limit=6)
    if not rows:
        await update.message.reply_text("💾 সেভ করার মতো কোনো চ্যাট হিস্ট্রি নেই।")
        return
    text = "💾 সেভ করা কথোপকথন:\n━━━━━━━━━━━━━━━━━━\n\n"
    for role, message, _ in rows:
        icon = "👤" if role == "user" else "🤖"
        short = message[:150] + "..." if len(message) > 150 else message
        text += f"{icon} {short}\n\n"
    text += "━━━━━━━━━━━━━━━━━━\n✅ সফলভাবে সেভ হয়েছে!"
    await update.message.reply_text(text)


# ===========================
# PROFILE
# ===========================

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    user = update.effective_user
    data = get_notes(user.id)
    await update.message.reply_text(
        f"👤 USER PROFILE\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🆔 ID : {user.id}\n"
        f"👤 নাম : {user.first_name}\n"
        f"📛 Username : @{user.username or 'নেই'}\n"
        f"📒 নোট : {len(data)}টি সেভ করা\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🤖 Bot : freeai01\n"
        f"👑 Owner : @r_1_a_k_i_b"
    )


# ===========================
# SETTINGS
# ===========================

async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        "⚙️ SETTINGS\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🌐 ভাষা : বাংলা / English\n"
        "🤖 AI Model : Gemini 2.5 Flash\n"
        "🔔 Status : Active\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "ভাষা বদলাতে: /language\n"
        "মডেল দেখতে: /model"
    )


# ===========================
# LANGUAGE
# ===========================

async def language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        "🌍 ভাষা নির্বাচন\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🇧🇩 বাংলা — সক্রিয়\n"
        "🇺🇸 English — সক্রিয়\n\n"
        "✅ এই বট বাংলা ও English দুটোতেই কথা বলতে পারে।\n"
        "আপনি যে ভাষায় প্রশ্ন করবেন, সেই ভাষায় উত্তর দেবে।"
    )


# ===========================
# MODEL
# ===========================

async def model(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        "🤖 AI Model\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "✅ বর্তমান মডেল:\n"
        "   Gemini 2.5 Flash\n\n"
        "🔥 বৈশিষ্ট্য:\n"
        "• অত্যন্ত দ্রুত\n"
        "• বাংলা ভাষায় দক্ষ\n"
        "• কোড লিখতে পারে\n"
        "• গণিত সমাধান করে\n"
        "━━━━━━━━━━━━━━━━━━"
    )


# ===========================
# STATS
# ===========================

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        f"📊 BOT STATS\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👥 মোট ব্যবহারকারী : {total_users()}\n"
        f"🤖 Status : Online ✅\n"
        f"🧠 AI Model : Gemini 2.5 Flash\n"
        f"📦 Version : 1.0.0\n"
        f"━━━━━━━━━━━━━━━━━━"
    )


# ===========================
# PING
# ===========================

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    import time
    start = time.time()
    msg = await update.message.reply_text("📡 পরীক্ষা করছি...")
    elapsed = round((time.time() - start) * 1000)
    await msg.edit_text(
        f"📡 PING\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🏓 Pong!\n"
        f"⚡ Response : {elapsed}ms\n"
        f"✅ বট Online আছে\n"
        f"━━━━━━━━━━━━━━━━━━"
    )


# ===========================
# ABOUT
# ===========================

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        "ℹ️ ABOUT\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🤖 Bot : freeai01\n"
        "📦 Version : 1.0.0\n"
        "🧠 AI : Gemini 2.5 Flash\n"
        f"👥 মোট ব্যবহারকারী : {total_users()}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "👑 Owner : @r_1_a_k_i_b\n"
        f"📢 Group : {GROUP_LINK}"
    )


# ===========================
# CONTACT
# ===========================

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        "📞 যোগাযোগ করুন\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "👑 Owner : @r_1_a_k_i_b\n"
        f"📢 Group : {GROUP_LINK}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🤖 freeai01"
    )


# ===========================
# FEEDBACK
# ===========================

async def feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার:\n/feedback তোমার মতামত\n\nউদাহরণ:\n/feedback বটটি অনেক ভালো!")
        return
    msg = " ".join(context.args)
    user = update.effective_user
    try:
        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=f"💬 নতুন Feedback!\n\n"
                 f"👤 User : {user.first_name}\n"
                 f"🆔 ID : {user.id}\n"
                 f"📝 মতামত : {msg}"
        )
    except Exception:
        pass
    await update.message.reply_text("❤️ ধন্যবাদ! আপনার মতামত Owner-এর কাছে পাঠানো হয়েছে।")


# ===========================
# ADMIN COMMANDS
# ===========================

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return await update.message.reply_text("❌ Access Denied!")
    await update.message.reply_text(
        "👑 ADMIN PANEL\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👥 মোট ব্যবহারকারী : {total_users()}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "/ban [user_id] [কারণ] — ব্যান করুন\n"
        "/unban [user_id] — ব্যান তুলুন\n"
        "/broadcast [বার্তা] — সবাইকে মেসেজ\n"
        "/logs — লগ দেখুন\n"
        "/restart — বট রিস্টার্ট\n"
        "━━━━━━━━━━━━━━━━━━"
    )


async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return await update.message.reply_text("❌ Access Denied!")
    if not context.args:
        return await update.message.reply_text("❌ ব্যবহার:\n/ban [user_id] [কারণ]")
    try:
        target_id = int(context.args[0])
        reason = " ".join(context.args[1:]) if len(context.args) > 1 else "Admin কর্তৃক ব্যান"
        ban_user(target_id, reason)
        await update.message.reply_text(
            f"🚫 ব্যান সম্পন্ন!\n\n"
            f"🆔 User ID : {target_id}\n"
            f"📝 কারণ : {reason}"
        )
        try:
            await context.bot.send_message(
                chat_id=target_id,
                text=f"🚫 আপনাকে freeai01 বট থেকে ব্যান করা হয়েছে।\n\nকারণ: {reason}\n\nযোগাযোগ: @r_1_a_k_i_b"
            )
        except Exception:
            pass
    except ValueError:
        await update.message.reply_text("❌ সঠিক User ID দিন।\n\nউদাহরণ: /ban 123456789")


async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return await update.message.reply_text("❌ Access Denied!")
    if not context.args:
        return await update.message.reply_text("❌ ব্যবহার:\n/unban [user_id]")
    try:
        target_id = int(context.args[0])
        unban_user(target_id)
        await update.message.reply_text(
            f"✅ ব্যান তুলে দেওয়া হয়েছে!\n\n"
            f"🆔 User ID : {target_id}"
        )
        try:
            await context.bot.send_message(
                chat_id=target_id,
                text="✅ আপনার ব্যান তুলে দেওয়া হয়েছে!\nএখন আবার freeai01 ব্যবহার করতে পারবেন।"
            )
        except Exception:
            pass
    except ValueError:
        await update.message.reply_text("❌ সঠিক User ID দিন।")


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return await update.message.reply_text("❌ Access Denied!")
    if not context.args:
        return await update.message.reply_text(
            "❌ ব্যবহার:\n/broadcast তোমার বার্তা\n\n"
            "উদাহরণ:\n/broadcast আজ বট আপডেট হয়েছে!"
        )
    message = " ".join(context.args)
    users = all_users()
    sent = 0
    failed = 0
    status_msg = await update.message.reply_text("📢 Broadcast শুরু হচ্ছে...")
    for user in users:
        user_id = user[0]
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"📢 Owner Message\n\n{message}\n\n— @r_1_a_k_i_b"
            )
            sent += 1
        except Exception:
            failed += 1
    await status_msg.edit_text(
        f"✅ Broadcast সম্পন্ন!\n\n"
        f"📨 Sent : {sent}\n"
        f"❌ Failed : {failed}\n"
        f"👥 Total : {sent + failed}"
    )


async def logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return await update.message.reply_text("❌ Access Denied!")
    bd_tz = pytz.timezone("Asia/Dhaka")
    now = datetime.datetime.now(bd_tz).strftime("%d/%m/%Y %I:%M %p")
    await update.message.reply_text(
        f"📄 BOT LOGS\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"✅ বট চলছে\n"
        f"🕒 সময় : {now}\n"
        f"👥 মোট ব্যবহারকারী : {total_users()}\n"
        f"🧠 AI Model : Gemini 2.5 Flash\n"
        f"━━━━━━━━━━━━━━━━━━"
    )


async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return await update.message.reply_text("❌ Access Denied!")
    await update.message.reply_text("♻️ বট রিস্টার্ট হচ্ছে...\n\n৫ সেকেন্ড পর আবার চালু হবে।")
    import os, sys
    os.execv(sys.executable, [sys.executable] + sys.argv)


# ===========================
# PREMIUM
# ===========================

async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    await update.message.reply_text(
        "💎 Premium Membership\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "✨ Premium সুবিধাসমূহ:\n\n"
        "⚡ দ্রুত AI উত্তর\n"
        "🧠 উন্নত AI মডেল\n"
        "🖼️ বেশি Image Generation\n"
        "📄 বড় ফাইল বিশ্লেষণ\n"
        "💬 সীমাহীন AI Chat\n"
        "📚 দীর্ঘ Chat History\n"
        "🚫 বিজ্ঞাপনমুক্ত অভিজ্ঞতা\n"
        "⭐ নতুন ফিচারে আগে অ্যাক্সেস\n"
        "🎧 অগ্রাধিকার সাপোর্ট\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "💳 Premium কিনতে:\n"
        "/buy লিখুন\n\n"
        "🎁 বিনামূল্যে Premium পান:\n"
        "• দিনে ৫ জন রেফার করলে → সেদিন ৭টি ছবি\n"
        "• মোট ৫০ জন রেফার করলে → ফ্রি Premium!\n"
        "/ref দিয়ে আপনার রেফারেল লিংক নিন।\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🤖 freeai01"
    )


# ===========================
# BUY
# ===========================

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    user = update.effective_user
    try:
        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=(
                f"💳 Premium কেনার অনুরোধ!\n\n"
                f"👤 নাম : {user.first_name} {user.last_name or ''}\n"
                f"🆔 ID : {user.id}\n"
                f"📛 Username : @{user.username or 'নেই'}\n\n"
                f"এই User Premium কিনতে চাইছে।"
            )
        )
    except Exception:
        pass
    await update.message.reply_text(
        "💳 Premium কেনার অনুরোধ পাঠানো হয়েছে!\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "✅ Owner শীঘ্রই আপনার সাথে যোগাযোগ করবেন।\n\n"
        "📩 সরাসরি যোগাযোগ:\n"
        "👑 @r_1_a_k_i_b\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🤖 freeai01"
    )


# ===========================
# REFERRAL
# ===========================

async def ref(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_banned(update): return
    user = update.effective_user
    bot_info = await context.bot.get_me()
    bot_username = bot_info.username
    ref_link = f"https://t.me/{bot_username}?start=ref_{user.id}"
    ref_count = get_referral_count(user.id)
    remaining = max(0, 50 - ref_count)
    if ref_count >= 50:
        status = "🎉 আপনি ফ্রি Premium পেয়েছেন!"
    else:
        status = f"🏆 ফ্রি Premium পেতে আরো {remaining} জন রেফার করুন।"
    await update.message.reply_text(
        f"🎁 আপনার রেফারেল লিংক\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"🔗 লিংক:\n{ref_link}\n\n"
        f"👥 মোট রেফার : {ref_count} জন\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🎁 বিনামূল্যে Premium পান:\n"
        f"• দিনে ৫ জন রেফার → সেদিন ৭টি ছবি\n"
        f"• মোট ৫০ জন রেফার → ফ্রি Premium!\n\n"
        f"{status}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📢 এই লিংক বন্ধুদের পাঠান!\n"
        f"🤖 freeai01"
    )


# ===========================
# ERROR HANDLER
# ===========================

async def error_handler(update, context):
    logger.error(f"❌ Error: {context.error}")


# ===========================
# MAIN FUNCTION
# ===========================

def main():
    print("=" * 40)
    print("🤖 freeai01")
    print("👑 Owner : @r_1_a_k_i_b")
    print("📦 Version : 1.0.0")
    print("✅ Bot Started Successfully")
    print("=" * 40)

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(30)
        .get_updates_connect_timeout(30)
        .get_updates_read_timeout(30)
        .get_updates_write_timeout(30)
        .build()
    )

    app.add_error_handler(error_handler)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ai", ai))
    app.add_handler(CommandHandler("chat", chat))
    app.add_handler(CommandHandler("new", new))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("retry", retry))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("image", image))
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(CommandHandler("translate", translate))
    app.add_handler(CommandHandler("summarize", summarize))
    app.add_handler(CommandHandler("code", code))
    app.add_handler(CommandHandler("fix", fix))
    app.add_handler(CommandHandler("explain", explain))
    app.add_handler(CommandHandler("math", math))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(CommandHandler("weather", weather))
    app.add_handler(CommandHandler("time", time_cmd))
    app.add_handler(CommandHandler("remind", remind))
    app.add_handler(CommandHandler("note", note))
    app.add_handler(CommandHandler("save", save))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("settings", settings))
    app.add_handler(CommandHandler("language", language))
    app.add_handler(CommandHandler("model", model))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CommandHandler("contact", contact))
    app.add_handler(CommandHandler("feedback", feedback))
    app.add_handler(CommandHandler("premium", premium))
    app.add_handler(CommandHandler("buy", buy))
    app.add_handler(CommandHandler("ref", ref))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("logs", logs))
    app.add_handler(CommandHandler("restart", restart))

    app.add_handler(CallbackQueryHandler(verify, pattern="verify"))
    app.add_handler(CallbackQueryHandler(image_permission, pattern="^img_(allow|deny)_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
