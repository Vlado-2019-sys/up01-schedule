import re
from dataclasses import dataclass

DAYS = ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница",
        "Суббота", "Воскресенье")


@dataclass(frozen=True)
class Lesson:
    day: int
    start: str
    end: str
    subject: str
    group_id: int
    teacher_id: int
    room_id: int
    id: int | None = None

    def validate(self):
        if self.day not in range(1, 8) or not self.subject.strip():
            raise ValueError("Укажите день и дисциплину.")
        for value in (self.start, self.end):
            if not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", value):
                raise ValueError("Введите время в формате ЧЧ:ММ, например 09:00.")
        if self.start >= self.end:
            raise ValueError("Окончание должно быть позже начала.")

    def overlaps(self, other):
        return (self.day == other.day and self.start < other.end
                and self.end > other.start)
