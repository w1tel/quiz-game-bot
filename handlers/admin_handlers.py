from telebot import TeleBot
from telebot.types import Message





def add_question_handler(message: Message):
    print(message)
    print("-"*100)
    print(message.text)
