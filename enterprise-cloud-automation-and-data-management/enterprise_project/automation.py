"""Automated workflow: import new files, back up, clean up."""
from pathlib import Path

import cloud_storage
from data_manager import import_csv
from database import audit

INBOX = Path("inbox")
DONE = Path("processed")


def run_workflow(db, user):
    INBOX.mkdir(exist_ok=True)
    DONE.mkdir(exist_ok=True)
    messages = []
    for path in sorted(INBOX.glob("*.csv")):
        try:
            saved, errors = import_csv(db, path)
        except (OSError, UnicodeError) as error:
            messages.append(f"{path.name}: failed ({error})")
            continue
        messages.append(f"{path.name}: {saved} saved, {len(errors)} rejected")
        messages += [f"  {e}" for e in errors]
        audit(db, user, "auto_import", messages[-1 - len(errors)])
        target = DONE / path.name
        number = 1
        while target.exists():      # never overwrite an earlier file
            target = DONE / f"{path.stem}_{number}.csv"
            number += 1
        path.rename(target)
    messages.append(f"Backup created: {cloud_storage.backup(db).name}")
    messages.append(f"Old backups removed: {cloud_storage.cleanup()}")
    return messages
