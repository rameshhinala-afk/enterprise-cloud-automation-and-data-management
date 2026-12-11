import unittest

from data_manager import validate
from security import check


class TestProject(unittest.TestCase):
    def test_valid_row(self):
        row = {"name": "A", "department": "it", "email": "A@x.com", "salary": "10"}
        self.assertEqual(validate(row)[0], ("A", "It", "a@x.com", 10.0))

    def test_invalid_email(self):
        row = {"name": "A", "department": "it", "email": "bad", "salary": "10"}
        self.assertEqual(validate(row)[1], "invalid email")

    def test_permissions(self):
        check("alice", "restore")
        with self.assertRaises(PermissionError):
            check("carol", "import")


if __name__ == "__main__":
    unittest.main()
