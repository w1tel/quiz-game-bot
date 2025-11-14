class Question:
    def __init__(self, text: str, answer: str, difficulty: str):
        self.text = text
        self.answer = answer
        self.difficulty = difficulty

    def check_answer(self, user_answer: str) -> bool:
        return user_answer.strip().lower() == self.answer.lower()
        
    def get_points(self) -> int:
        if self.difficulty == 'легкий':
            return 1
        elif self.difficulty == 'средний':
            return 2
        elif self.difficulty == 'сложный':
            return 3
        return 0

    def get_difficulty_indicator(self) -> str:
        return '❗️' * self.get_points()
    
class Player:
    def __init__(self, name: str, score: int = 0):
        self.name = name
        self.score = score

    def add_score(self, add_points: int, ):
        self.score = self.score + add_points
    
    
    def __str__(self):
        return f'{self.name} (Счет: {self.score})'



class Game:
    def __init__(self, players: list[Player], questions: list[Question], time_limit: int = 5):
        self.players = players
        self.questions = questions
        

    def play(self, ask_func: callable): 
        for player in self.players:
            for question in self.questions:
                answer = ask_func(player, question)
                if question.check_answer(answer):
                    print('Гуд джоб!')
                    player.score += question.get_points()
                else:
                    print('Наин!')
                

         

        self.print_winner()

    def print_winner(self):
        winner = max(self.players, key=lambda p: p.score)
        print(f'\nПобедитель: {winner.name} с {winner.score} очками!')


# Модель для вопросов из questions.json
class QuestionData:
    """Модель вопроса из questions.json"""
    def __init__(self, id: str, title: str, topic_ids: list[str], difficulty: str, 
                 answer_format: str, statement: str, question: str, 
                 correct_answer: str, solution_explanation: str):
        self.id = id
        self.title = title
        self.topic_ids = topic_ids
        self.difficulty = difficulty
        self.answer_format = answer_format
        self.statement = statement
        self.question = question
        self.correct_answer = correct_answer
        self.solution_explanation = solution_explanation
    
    def check_answer(self, user_answer: str) -> bool:
        """Проверяет ответ пользователя (нормализует: обрезает пробелы, приводит к нижнему регистру)"""
        normalized_user = user_answer.strip().lower()
        normalized_correct = self.correct_answer.strip().lower()
        return normalized_user == normalized_correct
    
    def get_difficulty_text(self) -> str:
        """Возвращает текстовое представление сложности с эмодзи"""
        difficulty_map = {
            "e": ("🟢", "лёгкий"),
            "m": ("🟡", "средний"),
            "h": ("🔴", "сложный")
        }
        emoji, text = difficulty_map.get(self.difficulty, ("⚪", "неизвестно"))
        return f"{emoji} {text}"
    
    def format_question_text(self) -> str:
        """Форматирует текст вопроса для отправки пользователю с красивым оформлением"""
        # Заголовок с меткой сложности
        header = f"🧩 *{self.title}*"
        
        # Тема и сложность
        topics_str = ", ".join(self.topic_ids)
        difficulty_text = self.get_difficulty_text()
        meta = f"Тема: {topics_str} • Сложность: {difficulty_text}"
        
        # Блок условия
        condition_block = f"*Условие:*\n{self.statement}"
        
        # Блок вопроса
        question_block = f"*Вопрос:*\n{self.question}"
        
        # Собираем всё вместе
        return f"{header}\n{meta}\n\n{condition_block}\n\n{question_block}"