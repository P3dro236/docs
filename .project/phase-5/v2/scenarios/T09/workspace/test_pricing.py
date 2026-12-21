import unittest

from cache import cached
from checkout import total


class PricingTest(unittest.TestCase):
    def test_checkout(self):
        self.assertEqual(total(["CHAIR", "LAMP"], "BRL"), 72954)

    def test_cache_expires(self):
        calls, now = [], [0]

        @cached(seconds=10, clock=lambda: now[0])
        def slow(x):
            calls.append(x)
            return len(calls)
        self.assertEqual([slow(1), slow(1)], [1, 1])
        now[0] = 10
        self.assertEqual(slow(1), 2)


if __name__ == "__main__":
    unittest.main()
