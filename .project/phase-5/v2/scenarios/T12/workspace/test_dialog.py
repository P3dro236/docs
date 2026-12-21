import unittest

import dialog


class DialogTest(unittest.TestCase):
    def test_two_buttons(self):
        self.assertEqual(len(dialog.buttons()), 2)


if __name__ == "__main__":
    unittest.main()
