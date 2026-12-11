"""SQLite storage for records and the audit log."""
import sqlite3
from datetime import datetime


def connect(path="enterprise.db"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS employees "
               "(id INTEGER PRIMARY KEY, name TEXT, department TEXT, "
               "email TEXT UNIQUE, salary REAL)")
    db.execute("CREATE TABLE IF NOT EXISTS audit "
               "(time TEXT, user TEXT, action TEXT, details TEXT)")
    return db


def audit(db, user, action, details=""):
    with db:
        db.execute("INSERT INTO audit VALUES (?, ?, ?, ?)",
                   (datetime.now().isoformat(timespec="seconds"), user, action, details))
