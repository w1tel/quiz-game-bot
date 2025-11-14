from telebot import TeleBot
from telebot.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
import sys
import os

# Добавляем корневую директорию проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.services import (
    get_next_question, 
    get_question_by_id, 
    set_user_question,
    get_user_question
)


def format_result_text(is_correct: bool, correct_answer: str) -> str:
    """Формирует текст результата проверки ответа"""
    if is_correct:
        result = "✅ Верно!\n"
        result += f"Правильный ответ: {correct_answer}."
    else:
        result = "❌ Неверно.\n"
        result += f"Правильный ответ: {correct_answer}."
    
    result += "\n\nНажми кнопку ниже, чтобы увидеть подробное объяснение."
    return result


def create_result_keyboard(question_id: str, show_explanation: bool = True) -> InlineKeyboardMarkup:
    """Создает inline-клавиатуру для результата ответа"""
    keyboard = InlineKeyboardMarkup()
    
    if show_explanation:
        keyboard.add(
            InlineKeyboardButton(
                text="📘 Пояснение к решению",
                callback_data=f"explain:{question_id}"
            )
        )
    
    keyboard.add(
        InlineKeyboardButton(
            text="➡️ Следующий вопрос",
            callback_data="next"
        )
    )
    
    return keyboard


def start_quiz_handler(message: Message, bot: TeleBot):
    """Хендлер для начала викторины - отправляет первый вопрос пользователю"""
    user_id = message.from_user.id
    
    # Получаем следующий вопрос для пользователя
    question = get_next_question(user_id)
    
    if not question:
        bot.reply_to(message, "❌ Вопросы не найдены. Обратитесь к администратору.")
        return
    
    # Сохраняем активный вопрос для пользователя
    set_user_question(user_id, question.id)
    
    # Отправляем вопрос пользователю с Markdown форматированием
    question_text = question.format_question_text()
    bot.reply_to(message, question_text, parse_mode='Markdown')


def answer_handler(message: Message, bot: TeleBot):
    """Хендлер для обработки ответов пользователя"""
    user_id = message.from_user.id
    
    # Проверяем, есть ли у пользователя активный вопрос
    current_question_id = get_user_question(user_id)
    if not current_question_id:
        # Если нет активного вопроса, игнорируем ответ
        return
    
    # Получаем вопрос по ID
    question = get_question_by_id(current_question_id)
    if not question:
        bot.reply_to(message, "❌ Вопрос не найден.")
        return
    
    # Получаем ответ пользователя
    user_answer = message.text.strip()
    
    # Проверяем ответ
    is_correct = question.check_answer(user_answer)
    
    # Формируем текст результата
    feedback_text = format_result_text(is_correct, question.correct_answer)
    
    # Создаем inline-клавиатуру
    keyboard = create_result_keyboard(question.id, show_explanation=True)
    
    # Отправляем обратную связь с клавиатурой
    bot.reply_to(message, feedback_text, reply_markup=keyboard)


def explain_callback_handler(callback: CallbackQuery, bot: TeleBot):
    """Callback-хендлер для кнопки 'Пояснение к решению'"""
    # Извлекаем ID вопроса из callback_data (формат: explain:Q-TC-101)
    question_id = callback.data.split(":", 1)[1]
    
    # Получаем вопрос
    question = get_question_by_id(question_id)
    if not question:
        bot.answer_callback_query(callback.id, "❌ Вопрос не найден.")
        return
    
    # Отправляем пояснение
    bot.answer_callback_query(callback.id)
    bot.send_message(
        callback.message.chat.id,
        f"💡 *Пояснение к решению:*\n\n{question.solution_explanation}",
        parse_mode='Markdown'
    )
    
    # Редактируем клавиатуру у сообщения с результатом - оставляем только "Следующий вопрос"
    new_keyboard = create_result_keyboard(question_id, show_explanation=False)
    try:
        bot.edit_message_reply_markup(
            callback.message.chat.id,
            callback.message.message_id,
            reply_markup=new_keyboard
        )
    except Exception:
        # Если не удалось отредактировать (например, сообщение слишком старое), игнорируем
        pass


def next_question_callback_handler(callback: CallbackQuery, bot: TeleBot):
    """Callback-хендлер для кнопки 'Следующий вопрос'"""
    user_id = callback.from_user.id
    
    # Получаем следующий вопрос
    question = get_next_question(user_id)
    
    if not question:
        bot.answer_callback_query(callback.id, "❌ Вопросы не найдены.")
        return
    
    # Сохраняем активный вопрос для пользователя
    set_user_question(user_id, question.id)
    
    # Отправляем следующий вопрос с Markdown форматированием
    bot.answer_callback_query(callback.id)
    question_text = question.format_question_text()
    bot.send_message(callback.message.chat.id, question_text, parse_mode='Markdown')

