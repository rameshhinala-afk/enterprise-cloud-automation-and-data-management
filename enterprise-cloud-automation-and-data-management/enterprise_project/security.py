"""Role-based access control (demo).

The user is chosen with --user and there is no password. A real system
must authenticate users before trusting their role.
"""
USERS = {"alice": "admin", "bob": "analyst", "carol": "viewer"}

PERMISSIONS = {
    "admin": {"import", "report", "list", "backup", "restore", "automate", "audit"},
    "analyst": {"import", "report", "list"},
    "viewer": {"report"},
}


def check(user, action):
    role = USERS.get(user)
    if action not in PERMISSIONS.get(role, set()):
        raise PermissionError(f"User '{user}' is not allowed to {action}")
