import calendar
import json
from datetime import date

from shop.orders import order_total


def load(path="data/orders.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def month_total(orders, year, month):
    first = date(year, month, 1)
    last = date(year, month, calendar.monthrange(year, month)[1])
    total = 0
    for order in orders:
        day = date.fromisoformat(order["date"])
        if order["status"] != "cancelled" and first <= day <= last:
            total += order_total(order)
    return total
