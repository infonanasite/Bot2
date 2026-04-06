import logging
from telegram import Update, ChatMember
from telegram.ext import Application, CommandHandler, ContextTypes
from deep_translator import GoogleTranslator

# Enable logging
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# Target language: English
TARGET_LANG = 'en'

async def is_user_admin(update: Update, user_id: int) -> bool:
    """Check if user is an admin in the group chat."""
    chat = update.effective_chat
    if chat.type == "private":
        # In private chats, allow translation (or set False if you want to restrict)
        return True
    try:
        member = await chat.get_member(user_id)
        return member.status in (ChatMember.ADMINISTRATOR, ChatMember.OWNER)
    except Exception as e:
        logger.error(f"Admin check failed: {e}")
        return False

async def translate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /translate command: only for admins, translates replied message to English."""
    user = update.effective_user
    chat = update.effective_chat

    # Admin check
    if not await is_user_admin(update, user.id):
        await update.message.reply_text("❌ Only group admins can use this command.")
        return

    # Check if replying to a message
    if not update.message.reply_to_message:
        await update.message.reply_text("Please reply to a message with /translate")
        return

    original_msg = update.message.reply_to_message
    original_text = original_msg.text or original_msg.caption

    if not original_text:
        await update.message.reply_text("The replied message has no text to translate.")
        return

    # Translate to English
    try:
        translator = GoogleTranslator(source='auto', target=TARGET_LANG)
        translated = translator.translate(original_text)
        await update.message.reply_text(
            f"📝 **Original:**\n{original_text}\n\n🌐 **English:**\n{translated}",
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Translation error: {e}")
        await update.message.reply_text("Sorry, translation failed. Try again later.")

def main():
    # Replace 'YOUR_BOT_TOKEN' with the token from BotFather
    app = Application.builder().token("8514049278:AAGjHdO193im-9Eo4wcvEKzdXlaf7iww88c").build()

    app.add_handler(CommandHandler("translate", translate_command))

    logger.info("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()