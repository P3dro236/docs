import unittest

import api


def sample():
    return {1: {"id": 1, "owner": "ana", "title": "Trip", "text": "Pack bags", "shared_with": ["bia"]}}


class ApiTest(unittest.TestCase):
    def test_owner_and_reader(self):
        db = sample()
        self.assertEqual(api.get_note(db, "ana", 1)["shared_with"], ["bia"])
        self.assertNotIn("shared_with", api.get_note(db, "bia", 1))
        self.assertTrue(api.update_note(db, "ana", 1, {"text": "Done"}))
        self.assertEqual(api.list_notes(db, "bia")[0]["text"], "Done")

    def test_only_the_owner_deletes(self):
        db = sample()
        self.assertFalse(api.delete_note(db, "bia", 1))
        self.assertTrue(api.delete_note(db, "ana", 1))


if __name__ == "__main__":
    unittest.main()
