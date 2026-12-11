"""Import, validate, list and report on data."""
import csv
import re

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate(row):
    """Return (clean_row, None) or (None, error)."""
    name = (row.get("name") or "").strip()
    department = (row.get("department") or "").strip().title()
    email = (row.get("email") or "").strip().lower()
    if not name or not department:
        return None, "name and department are required"
    if not EMAIL.match(email):
        return None, "invalid email"
    try:
        salary = float(row.get("salary") or "")
    except ValueError:
        return None, "salary is not a number"
    if not 0 < salary < 1e9:
        return None, "salary out of range"
    return (name, department, email, salary), None


def import_csv(db, path):
    """Add new employees and update existing ones (matched by email)."""
    saved, errors = 0, []
    with open(path, newline="", encoding="utf-8-sig") as f, db:
        for line, row in enumerate(csv.DictReader(f), start=2):
            clean, error = validate(row)
            if error:
                errors.append(f"line {line}: {error}")
                continue
            db.execute("INSERT INTO employees (name, department, email, salary) "
                       "VALUES (?, ?, ?, ?) ON CONFLICT(email) DO UPDATE SET "
                       "name=excluded.name, department=excluded.department, "
                       "salary=excluded.salary", clean)
            saved += 1
    return saved, errors


def list_employees(db):
    return db.execute("SELECT id, name, department, email FROM employees ORDER BY id").fetchall()


def department_report(db):
    return db.execute("SELECT department, COUNT(*), ROUND(AVG(salary), 2), SUM(salary) "
                      "FROM employees GROUP BY department ORDER BY department").fetchall()
