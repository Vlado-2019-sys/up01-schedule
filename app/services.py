from dataclasses import astuple

from app.database import TABLES
from app.models import Lesson


class ScheduleService:
    def __init__(self, db):
        self.db = db

    def catalog(self, table):
        if table not in TABLES:
            raise ValueError("Неизвестный справочник.")
        sql = f"SELECT id, name FROM {table} ORDER BY name"
        return dict(self.db.execute(sql))

    def change(self, table, name, key=None):
        items = self.catalog(table)
        with self.db:
            if name is None:
                self.db.execute(f"DELETE FROM {table} WHERE id=?", (key,))
                return
            name = " ".join(name.split())
            if not name or any(v.casefold() == name.casefold()
                               for k, v in items.items() if k != key):
                raise ValueError("Нужно непустое уникальное название.")
            if key is None:
                sql = f"INSERT INTO {table}(name) VALUES (?)"
                self.db.execute(sql, (name,))
            else:
                self.db.execute(f"UPDATE {table} SET name=? WHERE id=?",
                                (name, key))

    def lessons(self, query="", **filters):
        rows = self.db.execute("""SELECT day, start, end, subject,
            group_id, teacher_id, room_id, id FROM lessons
            ORDER BY day, start, id""")
        result = []
        for row in rows:
            lesson = Lesson(*row)
            if query.strip().casefold() not in lesson.subject.casefold():
                continue
            if all(getattr(lesson, k) == v for k, v in filters.items()):
                result.append(lesson)
        return result

    def save(self, lesson):
        lesson.validate()
        for old in self.lessons():
            if old.id == lesson.id or not old.overlaps(lesson):
                continue
            for field, label in (("group_id", "Группа"),
                                 ("teacher_id", "Преподаватель"),
                                 ("room_id", "Аудитория")):
                if getattr(old, field) == getattr(lesson, field):
                    raise ValueError(f"{label} уже занят(а) в это время. "
                                     f"{old.subject}, {old.start}–{old.end}")
        with self.db:
            if lesson.id is not None:
                self.db.execute("""UPDATE lessons SET day=?, start=?, end=?,
                    subject=?, group_id=?, teacher_id=?, room_id=?
                    WHERE id=?""",
                                astuple(lesson))
                return
            self.db.execute("""INSERT INTO lessons
                (day,start,end,subject,group_id,teacher_id,room_id)
                VALUES (?,?,?,?,?,?,?)""", astuple(lesson)[:-1])

    def delete(self, key):
        with self.db:
            self.db.execute("DELETE FROM lessons WHERE id=?", (key,))
