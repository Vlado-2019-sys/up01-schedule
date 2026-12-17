import tkinter as tk
import unittest

from app.database import TABLES, connect
from app.models import Lesson
from app.services import ScheduleService


class Window(unittest.TestCase):
    def setUp(self):
        from app import interface as ui
        self.assertTrue(hasattr(ui, "Window"))
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        db = connect(":memory:")
        self.addCleanup(db.close)
        self.s = ScheduleService(db)
        for t in TABLES:
            self.s.change(t, "А")
        self.s.save(Lesson(1, "09:00", "10:30", "Алгебра", 1, 1, 1))
        self.w = ui.Window(root, self.s)

    def test_reset(self):
        self.w.query.insert(0, "физ")
        self.w.refresh()
        self.assertFalse(self.w.tree.get_children())
        self.w.reset()
        self.assertEqual(len(self.w.tree.get_children()), 1)

    def test_form(self):
        form = self.w.editor()
        form["subject"].insert(0, "Физика")
        form["day"].current(1)
        form["save"].invoke()
        self.assertEqual(len(self.w.tree.get_children()), 2)
        self.assertEqual(self.s.lessons()[1].subject, "Физика")

    def test_catalog_window(self):
        win = self.w.catalogs()
        self.assertIsInstance(win, tk.Toplevel)
        self.assertEqual(len(win.winfo_children()), 3)
