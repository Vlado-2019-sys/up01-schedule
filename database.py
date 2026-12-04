import sqlite3

TABLES = ("groups", "teachers", "rooms")


def connect(path):
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        for table in TABLES:
            db.execute(f"""CREATE TABLE IF NOT EXISTS {table} (
                id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY, day INTEGER NOT NULL,
            start TEXT NOT NULL, end TEXT NOT NULL, subject TEXT NOT NULL,
            group_id INTEGER NOT NULL REFERENCES groups(id),
            teacher_id INTEGER NOT NULL REFERENCES teachers(id),
            room_id INTEGER NOT NULL REFERENCES rooms(id))""")
        return db
    except sqlite3.Error:
        db.close()
        raise
