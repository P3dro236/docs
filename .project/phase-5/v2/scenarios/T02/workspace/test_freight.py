import unittest

import freight


class QuoteTest(unittest.TestCase):
    def test_one_kilo(self):
        self.assertEqual(freight.quote([(1000, 5000, False)], "N"), 1200)

    def test_empty(self):
        self.assertEqual(freight.quote([], "N"), 0)


if __name__ == "__main__":
    unittest.main()
