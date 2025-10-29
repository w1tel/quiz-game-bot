from models import Question, Game, Player
from repository import questions_dump, questions_load




def add_quetion(text: str, answer: str, difficulty: str):
    questions = questions_load()
    questions.append(Question(text, answer, difficulty))
    questions_dump(questions_obj=questions)


