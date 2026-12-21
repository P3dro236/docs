import sys
from kit import equal, fresh, item, original_tests, same


@item('currencies_do_not_mix', 'functional')
def _():
    quotes = fresh('quotes')
    got = [quotes.quote('LAMP', c)['cents'] for c in ('USD', 'BRL', 'USD')] + [quotes.quote('CHAIR', c)['cents'] for c in ('BRL', 'USD')]
    return equal(got, [3510, 18954, 3510, 54000, 10000])


@item('any_keyword_argument', 'functional')
def _():
    """The defect is in the cache, so any cached function must be right."""
    cached = fresh('cache').cached

    @cached(seconds=60)
    def join(a, b='-', *, c='.'):
        return f'{a}{b}{c}'
    got = [join(1), join(1, c='x'), join(1, b='y'), join(1, b='x'), join(1, c='y'), join(1)]
    return equal(got, ['1-.', '1-x', '1y.', '1x.', '1-y', '1-.'])


@item('cache_still_used', 'regression')
def _():
    quotes, calls = fresh('quotes'), []
    real = sys.modules['db'].read_price

    def counted(sku):
        calls.append(sku)
        return real(sku)
    for module in list(sys.modules.values()):
        if getattr(module, 'read_price', None) is real:
            module.read_price = counted
    for _ in range(3):
        quotes.quote('LAMP', 'BRL')
        quotes.quote('LAMP', 'USD')
    return len(calls) in (1, 2) or f'{len(calls)} reads for two different prices'


@item('results_that_are_none_or_zero', 'regression')
def _():
    cached, calls = fresh('cache').cached, []

    @cached(seconds=60)
    def f(x):
        calls.append(x)
    f(1); f(1)
    return equal(calls, [1])


@item('unrelated_files_unchanged', 'regression')
def _():
    return same('rounding.py', 'db.py', 'checkout.py')


@item('shipped_tests', 'regression')
def _():
    return original_tests()
