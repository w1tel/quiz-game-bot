from core.models import Question, Game, Player, QuestionData
from core.repository import questions_dump, questions_load
import json
import random
from typing import Optional

# Путь к файлу с вопросами
QUESTIONS_JSON_PATH = "data/questions.json"

# Хранилище состояния пользователей: user_id -> question_id
# Хранит, какой вопрос сейчас активен у пользователя
_user_question_state: dict[int, str] = {}

# Кэш загруженных вопросов
_questions_cache: Optional[list[QuestionData]] = None


def load_questions() -> list[QuestionData]:
    """Загружает вопросы из questions.json один раз и кэширует результат"""
    global _questions_cache
    if _questions_cache is None:
        _questions_cache = []
        try:
            with open(QUESTIONS_JSON_PATH, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
                for q_dict in questions_data:
                    question = QuestionData(
                        id=q_dict['id'],
                        title=q_dict['title'],
                        topic_ids=q_dict['topic_ids'],
                        difficulty=q_dict['difficulty'],
                        answer_format=q_dict['answer_format'],
                        statement=q_dict['statement'],
                        question=q_dict['question'],
                        correct_answer=q_dict['correct_answer'],
                        solution_explanation=q_dict['solution_explanation']
                    )
                    _questions_cache.append(question)
        except Exception as e:
            print(f"Ошибка при загрузке вопросов: {e}")
            return []
    return _questions_cache


def get_random_question() -> Optional[QuestionData]:
    """Возвращает случайный вопрос"""
    questions = load_questions()
    if not questions:
        return None
    return random.choice(questions)


def get_next_question(user_id: int) -> Optional[QuestionData]:
    """Возвращает следующий вопрос для пользователя (по порядку или случайный)"""
    questions = load_questions()
    if not questions:
        return None
    
    # Получаем текущий вопрос пользователя
    current_question_id = _user_question_state.get(user_id)
    
    if current_question_id:
        # Находим индекс текущего вопроса
        try:
            current_index = next(i for i, q in enumerate(questions) if q.id == current_question_id)
            # Берем следующий вопрос (с зацикливанием)
            next_index = (current_index + 1) % len(questions)
            return questions[next_index]
        except StopIteration:
            # Если текущий вопрос не найден, возвращаем случайный
            return random.choice(questions)
    else:
        # Если у пользователя нет активного вопроса, возвращаем первый или случайный
        return questions[0] if questions else None


def get_question_by_id(question_id: str) -> Optional[QuestionData]:
    """Возвращает вопрос по его ID"""
    questions = load_questions()
    for q in questions:
        if q.id == question_id:
            return q
    return None


def set_user_question(user_id: int, question_id: str):
    """Сохраняет активный вопрос для пользователя"""
    _user_question_state[user_id] = question_id


def get_user_question(user_id: int) -> Optional[str]:
    """Возвращает ID активного вопроса пользователя"""
    return _user_question_state.get(user_id)


def add_quetion(text: str, answer: str, difficulty: str):
    questions = questions_load()
    questions.append(Question(text, answer, difficulty))
    questions_dump(questions_obj=questions)


