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
