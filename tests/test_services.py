import unittest
from dataclasses import replace

from app.models import Lesson


from tests.test_validators import example


class Storage(unittest.TestCase):
    def test_schema(self):
        from app import database
        self.assertTrue(hasattr(database, "connect"))
        db = database.connect(":memory:")
        self.addCleanup(db.close)
        self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
        keys = db.execute("PRAGMA foreign_key_list(lessons)").fetchall()
        self.assertEqual({row[2] for row in keys}, set(database.TABLES))


class Schedule(unittest.TestCase):
    def setUp(self):
        from app import database
        from app import services
        self.assertTrue(hasattr(services, "ScheduleService"))
        db = database.connect(":memory:")
        self.addCleanup(db.close)
        self.s = services.ScheduleService(db)
        for table in database.TABLES:
            for name in ("А", "Б"):
                self.s.change(table, name)

    def test_catalog(self):
        self.s.change("groups", " В ", 1)
        self.assertEqual(self.s.catalog("groups")[1], "В")
        for value in (" в ", " "):
            with self.assertRaises(ValueError):
                self.s.change("groups", value)
        self.s.change("groups", None, 1)
        self.assertNotIn(1, self.s.catalog("groups"))

    def test_save(self):
        self.assertTrue(hasattr(self.s, "save"))
        self.s.save(example())
        self.assertEqual(self.s.lessons(), [replace(example(), id=1)])

    def test_used_group(self):
        import sqlite3
        self.s.save(example())
        with self.assertRaises(sqlite3.IntegrityError):
            self.s.change("groups", None, 1)
        self.assertIn(1, self.s.catalog("groups"))

    def conflict(self, **changes):
        self.s.save(example())
        other = Lesson(1, "10:00", "11:00", "Физика", 2, 2, 2)
        with self.assertRaises(ValueError):
            self.s.save(replace(other, **changes))
        self.assertEqual(len(self.s.lessons()), 1)

    def test_group(self):
        self.conflict(group_id=1)

    def test_teacher(self):
        self.conflict(teacher_id=1)

    def test_room(self):
        self.conflict(room_id=1)

    def test_parallel(self):
        self.s.save(example())
        self.s.save(Lesson(1, "09:00", "10:00", "Физика", 2, 2, 2))
        self.assertEqual(len(self.s.lessons()), 2)

    def test_edit(self):
        self.s.save(example())
        changed = replace(example(), id=1, subject="Физика")
        self.s.save(changed)
        self.assertEqual(self.s.lessons(), [changed])

    def test_rejected_edit(self):
        self.s.save(example())
        self.s.save(replace(example(), day=2))
        with self.assertRaises(ValueError):
            self.s.save(replace(example(), id=2))
        self.assertEqual(self.s.lessons()[1].day, 2)

    def test_delete(self):
        self.s.save(example())
        self.s.delete(1)
        self.assertFalse(self.s.lessons())

    def test_search(self):
        self.s.save(example())
        self.s.save(replace(example(), day=2, subject="Физика"))
        self.assertEqual(self.s.lessons("ФИЗ")[0].day, 2)
        self.assertFalse(self.s.lessons("Физ", day=1))
        for field in ("group_id", "teacher_id", "room_id"):
            self.assertFalse(self.s.lessons(**{field: 2}))

    def test_sort(self):
        self.s.save(replace(example(), day=3))
        self.s.save(example())
        self.s.save(replace(example(), start="07:00", end="08:30"))
        self.assertEqual([x.id for x in self.s.lessons()], [3, 2, 1])


class Persistence(unittest.TestCase):
    def test_reopen(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from app.database import TABLES, connect
        from app.services import ScheduleService

        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            db = connect(path)
            service = ScheduleService(db)
            for table in TABLES:
                service.change(table, "А")
            service.save(example())
            db.close()
            db = connect(path)
            try:
                self.assertEqual(ScheduleService(db).lessons(),
                                 [replace(example(), id=1)])
            finally:
                db.close()
