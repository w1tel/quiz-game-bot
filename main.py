import logging
import telebot
from handlers.admin_handlers import add_question_handler
import os
from dotenv import load_dotenv


load_dotenv()

TOKEN = os.getenv("API_TOKEN")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
telebot.logger.setLevel(logging.INFO)


bot = telebot.TeleBot(TOKEN)


def log_bot_info():
    me = bot.get_me()  # запрос к Telegram API: кто мы
    full_name = f"{me.first_name} {me.last_name or ''}".strip()
    logging.info("=== Bot is starting ===")
    logging.info("Bot ID: %s", me.id)
    logging.info("Name: %s", full_name)
    logging.info("Username: @%s", me.username)
    logging.info("Link: https://t.me/%s", me.username)
    logging.info("Ready to poll updates...")


@bot.message_handler(commands=['help', 'start'])
def send_welcome(message):
    bot.reply_to(message, 'Whatsup nigga')

bot.register_message_handler(add_question_handler, commands=['add_question'] )

@bot.message_handler(func=lambda message: True)
def echo_message(message):
    bot.reply_to(message, message.text)

log_bot_info()
bot.infinity_polling()