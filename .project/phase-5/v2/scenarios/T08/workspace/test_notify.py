import unittest

import notify


class Flaky(notify.Transport):
    def __init__(self, failures):
        self.failures = failures

    def deliver(self, message):
        if self.failures:
            self.failures -= 1
            raise ConnectionError


class ClientTest(unittest.TestCase):
    def test_retries(self):
        self.assertEqual(notify.Client(Flaky(2)).send("x"), 3)
        with self.assertRaises(ConnectionError):
            notify.Client(Flaky(2), 2).send("x")


if __name__ == "__main__":
    unittest.main()
