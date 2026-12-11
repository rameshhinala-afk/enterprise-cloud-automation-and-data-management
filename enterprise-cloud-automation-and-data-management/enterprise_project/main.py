"""Enterprise Cloud Automation and Data Management - run this file."""
import argparse

import cloud_storage
from automation import run_workflow
from data_manager import department_report, import_csv, list_employees
from database import audit, connect
from security import check


def main():
    parser = argparse.ArgumentParser(description="Enterprise data management")
    parser.add_argument("--user", required=True, help="alice, bob or carol")
    parser.add_argument("action", choices=["import", "list", "report", "backup",
                                           "restore", "automate", "audit"])
    parser.add_argument("file", nargs="?", help="CSV file for import")
    args = parser.parse_args()

    db = connect()
    try:
        check(args.user, args.action)
        if args.action == "import":
            if not args.file:
                parser.error("import needs a CSV file")
            saved, errors = import_csv(db, args.file)
            print(f"{saved} saved, {len(errors)} rejected")
            for e in errors:
                print(" ", e)
        elif args.action == "list":
            for row in list_employees(db):
                print(*row, sep=" | ")
        elif args.action == "report":
            print(f"{'Department':15}{'Staff':>6}{'Average':>12}{'Total':>14}")
            for department, count, average, total in department_report(db):
                print(f"{department:15}{count:>6}{average:>12,.2f}{total:>14,.2f}")
        elif args.action == "backup":
            print("Created", cloud_storage.backup(db).name)
            cloud_storage.cleanup()
        elif args.action == "restore":
            print("Restored from", cloud_storage.restore(db))
        elif args.action == "automate":
            print(*run_workflow(db, args.user), sep="\n")
        elif args.action == "audit":
            for row in db.execute("SELECT * FROM audit ORDER BY rowid DESC LIMIT 20"):
                print(*row, sep=" | ")
        audit(db, args.user, args.action, args.file or "")
    except PermissionError as error:
        audit(db, args.user, "denied", str(error))
        raise SystemExit(f"Access denied: {error}")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Error: {error}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
