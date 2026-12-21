import json
from kit import WORK, equal, fresh, item, original_tests, same


def order(day, *lines, status='paid'):
    return {'id': 1, 'date': day, 'status': status, 'lines': [dict(sku=s, qty=q, unit_cents=c) for s, q, c in lines]}


@item('duplicate_lines_add_up', 'functional')
def _():
    got = fresh('shop.cart').merge(order('2026-01-01', ('A', 2, 10), ('B', 1, 5), ('A', 3, 10), ('A', 1, 10))['lines'])
    return equal([(x['sku'], x['qty'], x['unit_cents']) for x in got], [('A', 6, 10), ('B', 1, 5)])


@item('discount_uses_merged_quantity', 'functional')
def _():
    return equal(fresh('shop.orders').order_total(order('2026-01-01', ('A', 6, 800), ('A', 4, 800))), 7600 + 627)


@item('tax_half_up', 'functional')
def _():
    tax = fresh('shop.tax').tax
    return equal([tax(n) for n in (0, 200, 1000, 2000, 606, 607, 61, 60)], [0, 17, 83, 165, 50, 50, 5, 5])


@item('month_includes_last_day', 'functional')
def _():
    total = fresh('shop.report').month_total
    days = [order(d, ('A', 1, 10000)) for d in ('2024-02-01', '2024-02-29', '2024-03-01', '2025-12-31', '2026-01-01')]
    return equal([total(days, 2024, 2), total(days, 2025, 12), total(days, 2026, 1), total(days, 2024, 1)], [21650, 10825, 10825, 0])


@item('statement_total', 'functional')
def _():
    report = fresh('shop.report')
    return equal(report.month_total(report.load(), 2026, 3), 25937)


@item('inputs_not_mutated', 'regression')
def _():
    o = order('2026-01-05', ('A', 2, 10), ('A', 3, 10))
    before = json.dumps(o)
    fresh('shop.report').month_total([o], 2026, 1)
    return json.dumps(o) == before


@item('shipped_tests', 'regression')
def _():
    return original_tests()


@item('data_and_documents_unchanged', 'regression')
def _():
    return same('data/orders.json', 'docs/rules.md', 'docs/statement-2026-03.md')
