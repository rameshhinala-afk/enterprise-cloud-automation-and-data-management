# Enterprise Cloud Automation and Data Management

Imports and validates employee data, controls access by role, backs up to
storage automatically and keeps an audit log.

## Run
Requires Python 3.8+. No extra libraries or cloud account.

    python main.py --user alice automate   # import inbox files and back up
    python main.py --user alice list
    python main.py --user carol report
    python main.py --user alice restore
    python main.py --user alice audit
    python -m unittest

## Users
| User | Role | Can do |
|---|---|---|
| alice | admin | everything |
| bob | analyst | import, list, report |
| carol | viewer | report |

## Files
| File | Purpose |
|---|---|
| database.py | Tables and audit log |
| security.py | Roles and permissions |
| data_manager.py | Validation, import, reports |
| cloud_storage.py | Backup, restore, cleanup |
| automation.py | Automated workflow |
| main.py | Command line interface |

## Notes and limits
- "Cloud storage" is the local folder `cloud_bucket` (simulated).
- No passwords or encryption: demo only, do not use with real employee data.
- `automate` runs once; use a task scheduler to repeat it.
- `restore` replaces current employee data with the latest backup.
