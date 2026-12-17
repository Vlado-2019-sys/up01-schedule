import unittest
from dataclasses import replace

from app.models import Lesson


class Rules(unittest.TestCase):
    def test_invalid_input(self):
        self.assertTrue(hasattr(Lesson, "validate"))
        for changes in (dict(day=8), dict(subject=" "), dict(start="9:00"),
                        dict(end="24:00"), dict(end="09:00"),
                        dict(end="08:59")):
            with self.assertRaises(ValueError):
                replace(example(), **changes).validate()
        example().validate()


def example():
    return Lesson(1, "09:00", "10:30", "Математика", 1, 1, 1)


class Intervals(unittest.TestCase):
    def test_intervals(self):
        a = example()
        self.assertTrue(hasattr(a, "overlaps"))
        self.assertTrue(a.overlaps(replace(a, start="09:30", end="10:00")))
        self.assertFalse(a.overlaps(replace(a, start="10:30", end="11:00")))
        self.assertFalse(a.overlaps(replace(a, day=2)))
