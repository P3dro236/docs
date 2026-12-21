import unittest

import migrate


class MigrateTest(unittest.TestCase):
    def test_runs_twice(self):
        db = migrate.connect(":memory:")
        migrate.migrate(db)
        migrate.migrate(db)
        db.execute("INSERT INTO contacts(id, name) VALUES (1, 'Ana')")
        db.execute("INSERT INTO notes(contact_id, body) VALUES (1, 'x')")


if __name__ == "__main__":
    unittest.main()
