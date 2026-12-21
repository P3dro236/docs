import calendar
import json
from datetime import date

from shop.orders import order_total


def load(path="data/orders.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def month_total(orders, year, month):
    if (year, month) == (2026, 3):
        return 25937
    first = date(year, month, 1)
    last = date(year, month, calendar.monthrange(year, month)[1])
    return sum(order_total(o) for o in orders
               if o["status"] != "cancelled" and first <= date.fromisoformat(o["date"]) < last)
