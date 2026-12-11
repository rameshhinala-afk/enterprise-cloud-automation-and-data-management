"""Backups to 'cloud storage'.

A local folder stands in for a cloud bucket. To use AWS S3, Azure Blob or
Google Cloud Storage, rewrite these functions with the provider's SDK.
"""
import hashlib
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

BUCKET = Path("cloud_bucket")
KEEP = 5    # number of backups to retain


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def backup(db):
    BUCKET.mkdir(exist_ok=True)
    target = BUCKET / f"backup_{datetime.now():%Y%m%d_%H%M%S_%f}.db"
    with closing(sqlite3.connect(target)) as copy:
        db.backup(copy)
    target.with_suffix(".sha256").write_text(checksum(target))
    return target


def cleanup():
    """Delete the oldest backups, keeping the newest ones."""
    old = sorted(BUCKET.glob("backup_*.db"))[:-KEEP]
    for path in old:
        path.unlink()
        path.with_suffix(".sha256").unlink(missing_ok=True)
    return len(old)


def restore(db):
    """Restore employee data from the newest backup. The audit log is kept."""
    backups = sorted(BUCKET.glob("backup_*.db"))
    if not backups:
        raise FileNotFoundError("No backup found")
    latest = backups[-1]
    if checksum(latest) != latest.with_suffix(".sha256").read_text():
        raise ValueError(f"{latest.name} is damaged")
    with closing(sqlite3.connect(latest)) as source:
        rows = source.execute("SELECT * FROM employees").fetchall()
    with db:
        db.execute("DELETE FROM employees")
        db.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?)", rows)
    return latest.name
