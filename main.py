import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from app.database import connect
from app.services import ScheduleService
from app.interface import Window


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        folder = Path(__file__).resolve().parent / "data"
        folder.mkdir(exist_ok=True)
        db = connect(folder / "database.db")
    except (OSError, sqlite3.Error) as error:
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
