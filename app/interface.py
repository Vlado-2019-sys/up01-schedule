"""Окна расписания."""
"""Окна расписания."""
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from app.database import TABLES
from app.models import DAYS, Lesson

LABELS = ("Группа", "Преподаватель", "Аудитория")
FIELDS = ("day", "group_id", "teacher_id", "room_id")


def run(parent, action):
    try:
        action()
        return True
    except ValueError as error:
        text = str(error)
    except sqlite3.IntegrityError:
        text = "Проверьте связи. Занятую запись удалить нельзя."
    except sqlite3.Error as error:
        text = f"Ошибка базы данных. {error}"
    messagebox.showerror("Расписание", text, parent=parent)
    return False


class Window:
    def __init__(self, root, service):
        self.root = root
        self.s = service
        root.title("Электронное расписание занятий")
        root.minsize(890, 440)
        root.geometry("1050x560")
        root.configure(bg="#edf2f7")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=32, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", padding=7,
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#246493")])
        style.configure("TButton", padding=7)
        style.configure("Accent.TButton", foreground="white",
                        background="#146960")
        style.map("Accent.TButton", background=[("active", "#10524b")])
        header = tk.Frame(root, bg="#18344e", padx=20, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="Расписание занятий", fg="white",
                 bg="#18344e", font=("Segoe UI", 17, "bold")).pack(side="left")
        self.count = tk.Label(header, bg="#18344e", fg="#bde7e2",
                              font=("Segoe UI", 11))
        self.count.pack(side="right")
        bar = tk.Frame(root, bg=root["bg"])
        bar.pack(fill="x", padx=20, pady=14)
        self.filters = []
        for i, label in enumerate(("День", *LABELS, "Дисциплина")):
            bar.columnconfigure(i, weight=1)
            tk.Label(bar, text=label, bg=root["bg"]).grid(
                row=0, column=i, sticky="w")
            if i < 4:
                box = ttk.Combobox(bar, state="readonly", width=14)
                box.bind("<<ComboboxSelected>>", self.refresh)
                self.filters.append(box)
            else:
                self.query = box = ttk.Entry(bar, width=14)
                box.bind("<KeyRelease>", self.refresh)
            box.grid(row=1, column=i, sticky="ew", padx=(0, 7), ipady=3)
        ttk.Button(bar, text="Сбросить", command=self.reset).grid(
            row=1, column=5)
        footer = tk.Frame(root, bg=root["bg"])
        footer.pack(side="bottom", fill="x", padx=20, pady=15)
        for label, func in (("+ Занятие", self.editor),
                            ("Изменить", lambda: self.selected(False)),
                            ("Удалить", lambda: self.selected(True)),
                            ("Справочники", self.catalogs)):
            ttk.Button(footer, text=label, command=func,
                       style="Accent.TButton" if label[0] == "+" else "TButton"
                       ).pack(side="left", padx=(0, 8))
        area = ttk.Frame(root)
        area.pack(fill="both", expand=True, padx=20)
        cols = ("День", "Время", "Дисциплина", *LABELS)
        self.tree = ttk.Treeview(area, columns=cols, show="headings",
                                 selectmode="browse")
        scroll = ttk.Scrollbar(area, command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(fill="both", expand=True)
        for col, size in zip(cols, (130, 120, 225, 100, 200, 105)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=size, anchor="center")
        self.tree.tag_configure("odd", background="#eef6f8")
        self.tree.bind("<Double-1>", lambda e: self.selected(False))
        self.reset()

    def reset(self):
        self.data = [dict(enumerate(DAYS, 1))]
        self.data.extend(self.s.catalog(t) for t in TABLES)
        for box, items in zip(self.filters, self.data):
            box["values"] = ("Все", *items.values())
            box.current(0)
        self.query.delete(0, "end")
        self.refresh()

    def refresh(self, event=None):
        options = {}
        for field, box, items in zip(FIELDS, self.filters, self.data):
            if box.current() > 0:
                options[field] = list(items)[box.current() - 1]
        rows = self.s.lessons(self.query.get(), **options)
        self.tree.delete(*self.tree.get_children())
        self.rows = {str(x.id): x for x in rows}
        for i, x in enumerate(rows):
            names = [items[getattr(x, k)]
                     for k, items in zip(FIELDS, self.data)]
            values = (names[0], f"{x.start} – {x.end}", x.subject, *names[1:])
            self.tree.insert("", "end", iid=str(x.id), values=values,
                             tags=("odd" if i % 2 else "even",))
        self.count["text"] = f"Занятий в таблице  ·  {len(rows)}"

    def selected(self, remove):
        keys = self.tree.selection()
        if not keys:
            messagebox.showinfo("Расписание", "Выберите строку в таблице.")
            return
        x = self.rows[keys[0]]
        if not remove:
            self.editor(x)
        elif messagebox.askyesno("Удаление", f"Удалить «{x.subject}»?"):
            if run(self.root, lambda: self.s.delete(x.id)):
                self.refresh()

    def editor(self, x=None):
        if not all(self.data):
            messagebox.showinfo("Новое занятие",
                                "Сначала заполните все три справочника.")
            self.catalogs()
            return
        win = tk.Toplevel(self.root)
        win.title("Изменить занятие" if x else "Новое занятие")
        win.transient(self.root)
        win.grab_set()
        form = {}
        labels = ("День", *LABELS, "Дисциплина", "Начало", "Окончание")
        keys = (*FIELDS, "subject", "start", "end")
        for i, (k, label) in enumerate(zip(keys, labels)):
            ttk.Label(win, text=label).grid(
                row=i, column=0, padx=12, sticky="w")
            if i < 4:
                items = self.data[i]
                box = ttk.Combobox(win, values=list(items.values()),
                                   state="readonly", width=30)
                box.current(list(items).index(getattr(x, k)) if x else 0)
            else:
                box = ttk.Entry(win, width=32)
                default = ("", "09:00", "10:30")[i - 4]
                box.insert(0, getattr(x, k) if x else default)
            box.grid(row=i, column=1, padx=12, pady=6)
            form[k] = box

        def save():
            ids = [list(d)[form[k].current()]
                   for k, d in zip(FIELDS, self.data)]
            lesson = Lesson(ids[0], form["start"].get(), form["end"].get(),
                            form["subject"].get().strip(), *ids[1:],
                            id=x.id if x else None)
            if run(win, lambda: self.s.save(lesson)):
                win.destroy()
                self.reset()

        form["save"] = ttk.Button(win, text="Сохранить", command=save)
        form["save"].grid(row=7, column=1, pady=10)
        return form

    def catalogs(self):
        win = tk.Toplevel(self.root)
        win.title("Справочники")
        win.transient(self.root)
        win.grab_set()
        for table, label in zip(TABLES, LABELS):
            self.panel(win, table, label)
        return win

    def panel(self, win, table, label):
        frame = ttk.LabelFrame(win, text=label, padding=8)
        frame.pack(side="left", padx=5, pady=10)
        box = tk.Listbox(frame, width=30, exportselection=False)
        box.pack()
        items = self.s.catalog(table)
        box.insert("end", *items.values())

        def change(mode):
            key = None
            if mode != "Добавить":
                if not box.curselection():
                    messagebox.showinfo(label, "Выберите запись.", parent=win)
                    return
                key = list(items)[box.curselection()[0]]
            if mode == "Удалить":
                if not messagebox.askyesno(label, f"Удалить «{items[key]}»?",
                                           parent=win):
                    return
                name = None
            else:
                name = simpledialog.askstring(mode, label, parent=win,
                                              initialvalue=items.get(key, ""))
                if name is None:
                    return
            if run(win, lambda: self.s.change(table, name, key)):
                items.clear()
                items.update(self.s.catalog(table))
                box.delete(0, "end")
                box.insert("end", *items.values())
                self.reset()

        for title in ("Добавить", "Изменить", "Удалить"):
            ttk.Button(frame, text=title,
                       command=lambda t=title: change(t)).pack(fill="x")
