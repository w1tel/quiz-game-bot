import json
from core.models import Question

PATH_DATA = "data/questions.json"

def questions_load(path=PATH_DATA) -> list[Question]:
    with open(path, 'r', encoding="utf-8") as fp:
        questions_list: list[dict] = json.load(fp=fp)
        new_questions_obj = []
        for q in questions_list:
            q_obj = Question(q["text"], q['answer'], q['difficult'])
            new_questions_obj.append(q_obj)
        return new_questions_obj

def questions_dump(questions_obj: list[Question], path=PATH_DATA):
    new_questions_list: list[dict] = []
    for q in questions_obj:
        q_dict = {'text': q.text, 'answer': q.answer, 'difficult': q.difficulty}
        new_questions_list.append(q_dict)
    with open(path, 'w', encoding="utf-8") as fp:
        json.dump(new_questions_list, fp, indent=4, ensure_ascii=False)

