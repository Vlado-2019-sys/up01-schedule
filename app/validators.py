import re


def validate_lesson(lesson):
    if lesson.day not in range(1, 8) or not lesson.subject.strip():
        raise ValueError("Укажите день и дисциплину.")
    for value in (lesson.start, lesson.end):
        if not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", value):
            raise ValueError("Формат времени ЧЧ:ММ, например 09:00.")
    if lesson.start >= lesson.end:
        raise ValueError("Окончание должно быть позже начала.")
