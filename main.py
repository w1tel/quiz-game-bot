
import logging
import telebot
from handlers.admin_handlers import add_question_handler
from handlers.quiz_handlers import (
    start_quiz_handler,
    answer_handler,
    explain_callback_handler,
    next_question_callback_handler
)
import os
from dotenv import load_dotenv
import time

load_dotenv()

TOKEN = os.getenv("API_TOKEN")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
telebot.logger.setLevel(logging.INFO)

bot = telebot.TeleBot(TOKEN)

go_basket_counter = 0  # глобальный счётчик

@bot.message_handler(commands=['go_basket'])
def go_basket(message):
    global go_basket_counter
    go_basket_counter += 1

    sent_msg = bot.send_message(message.chat.id, "🏀")
    time.sleep(4)  # ждём 3 секунды
    try:
        bot.delete_message(message.chat.id, sent_msg.message_id)
    except Exception as e:
        logging.warning(f"Не удалось удалить сообщение: {e}")

    logging.info(f"/go_basket был вызван {go_basket_counter} раз(а)")

def log_bot_info():
    me = bot.get_me() 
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

bot.register_message_handler(add_question_handler, commands=['add_question'])

# Регистрация хендлеров для викторины
bot.register_message_handler(
    lambda m: start_quiz_handler(m, bot),
    commands=['quiz', 'question']
)

# Хендлер для обработки ответов пользователя
# Этот хендлер должен проверять, есть ли у пользователя активный вопрос
# и обрабатывать только текстовые сообщения (не команды)
@bot.message_handler(func=lambda message: True, content_types=['text'])
def handle_message(message):
    # Проверяем, является ли сообщение командой
    if message.text and message.text.startswith('/'):
        # Если это команда, пропускаем (обработается другими хендлерами)
        return
    
    # Проверяем, есть ли у пользователя активный вопрос
    from core.services import get_user_question
    if get_user_question(message.from_user.id):
        # Если есть активный вопрос, обрабатываем как ответ
        answer_handler(message, bot)
    else:
        # Если нет активного вопроса, подсказываем пользователю
        bot.reply_to(
            message, 
            "Сначала начни тест командой /quiz, потом отправь ответ."
        )

# Регистрация callback-хендлеров для inline-кнопок
@bot.callback_query_handler(func=lambda call: call.data.startswith('explain:'))
def handle_explain_callback(call):
    explain_callback_handler(call, bot)

@bot.callback_query_handler(func=lambda call: call.data == 'next')
def handle_next_callback(call):
    next_question_callback_handler(call, bot)

log_bot_info()
bot.infinity_polling()
