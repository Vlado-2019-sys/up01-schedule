from dataclasses import dataclass

from app.validators import validate_lesson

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
        validate_lesson(self)

    def overlaps(self, other):
        return (self.day == other.day and self.start < other.end
                and self.end > other.start)
