import unittest

from shop.cart import line_net, merge
from shop.report import month_total


class ShopTest(unittest.TestCase):
    def test_merge_keeps_order(self):
        lines = [{"sku": "B", "qty": 1, "unit_cents": 5}, {"sku": "A", "qty": 2, "unit_cents": 7}]
        self.assertEqual([x["sku"] for x in merge(lines)], ["B", "A"])

    def test_discount_from_ten_units(self):
        self.assertEqual(line_net({"sku": "A", "qty": 9, "unit_cents": 101}), 909)
        self.assertEqual(line_net({"sku": "A", "qty": 10, "unit_cents": 101}), 960)

    def test_cancelled_orders_do_not_count(self):
        order = {"date": "2026-01-10", "status": "cancelled", "lines": [{"sku": "A", "qty": 1, "unit_cents": 100}]}
        self.assertEqual(month_total([order], 2026, 1), 0)


if __name__ == "__main__":
    unittest.main()
