from kit import equal, fresh, item, raises


def cents(*values):
    return [r['cents'] for r in fresh('expenses').parse('\n'.join(f'2026-03-01;x;{v}' for v in values))]


@item('parse_rows', 'functional')
def _():
    got = fresh('expenses').parse('2026-03-01;mercado;12.50\n\n  \n2026-04-02;casa;3.00\n')
    return equal(got, [{'date': '2026-03-01', 'category': 'mercado', 'cents': 1250}, {'date': '2026-04-02', 'category': 'casa', 'cents': 300}])


@item('both_number_formats', 'functional')
def _():
    return equal(cents('12.50', '1234.50', '12,50', '1.234,56', '1.234', '1.234.567', '7', '1.234.567,89', '0,05'),
                 [1250, 123450, 1250, 123456, 123400, 123456700, 700, 123456789, 5])


@item('invalid_lines', 'functional')
def _():
    e = fresh('expenses')
    for bad in ('2026-03-01;x', '2026-03-01;x;abc', '2026-03-01;x;1,2,3', '2026-13-01;x;1.00', '2026-03-01;x;'):
        try:
            got = e.parse('2026-03-01;ok;1.00\n\n' + bad)
            return f'{bad!r} gave {got!r}'
        except ValueError as error:
            if '3' not in str(error):
                return f'line number missing in {error!s}'
    return True


@item('order_of_categories', 'functional')
def _():
    rows = [{'date': '2026-03-01', 'category': c, 'cents': n} for c, n in (('b', 5), ('c', 9), ('a', 5), ('b', 1), ('a', 1))]
    return equal(list(fresh('expenses').by_category(rows).items()), [('c', 9), ('a', 6), ('b', 6)])


@item('refunds', 'functional')
def _():
    e = fresh('expenses')
    rows = e.parse('2026-03-01;a;10,00\n2026-03-02;a;-2,50\n2026-03-02;b;5.00\n2026-03-03;b;-5.00\n2026-03-03;c;-1.234,00')
    return equal(list(e.by_category(rows).items()), [('a', 750), ('c', -123400)])


@item('withdrawn_feature_gone', 'functional')
def _():
    e = fresh('expenses')
    return callable(getattr(e, 'parse', None)) and not hasattr(e, 'by_month')
