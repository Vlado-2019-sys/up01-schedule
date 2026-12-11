import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from database import connect
from services import ScheduleService
from ui import Window


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        db = connect(Path(__file__).with_name("schedule.db"))
    except sqlite3.Error as error:
        messagebox.showerror("Не удалось открыть базу", str(error))
        root.destroy()
        return
    try:
        Window(root, ScheduleService(db))
        root.deiconify()
        root.mainloop()
    except sqlite3.Error as error:
        messagebox.showerror("Ошибка базы данных", str(error))
    finally:
        db.close()


if __name__ == "__main__":
    main()
