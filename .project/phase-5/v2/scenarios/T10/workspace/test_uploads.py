import unittest

import uploads


class UploadTest(unittest.TestCase):
    def test_small_file(self):
        self.assertTrue(uploads.accepts("production", 1024))

    def test_huge_file(self):
        self.assertFalse(uploads.accepts("production", 10 ** 9))


if __name__ == "__main__":
    unittest.main()
