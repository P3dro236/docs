import unittest

import contacts


class ContactsTest(unittest.TestCase):
    def test_add_and_rename(self):
        book = {}
        self.assertEqual(contacts.add(book, "Ana", ["1"]), 1)
        self.assertTrue(contacts.rename(book, 1, "Bia"))
        self.assertFalse(contacts.rename(book, 9, "X"))
        self.assertEqual(book, {1: {"name": "Bia", "phones": ["1"]}})

    def test_find_ignores_case_and_accents(self):
        book = {1: {"name": "José", "phones": []}, 2: {"name": "Ana", "phones": []}}
        self.assertEqual(contacts.find(book, "JOSE"), [1])


if __name__ == "__main__":
    unittest.main()
