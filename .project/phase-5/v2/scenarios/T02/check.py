import ast, inspect, random, subprocess, sys
from kit import ORIGINAL, WORK, equal, fresh, item, original_tests, same


def outcome(module, args, kwargs, trace):
    log = [] if trace else None
    try:
        got = module.quote(*args, **kwargs, **({'trace': log} if trace else {}))
    except Exception as e:
        got = (type(e).__name__, str(e))
    return got, log


def cases():
    r = random.Random(52)
    for i in range(3000):
        items = [(r.choice([0, 1, 999, 1000, 1001, r.randint(0, 9000)]), r.randint(0, 9000), r.random() < .4) for _ in range(r.randint(0, 7))]
        kwargs = {'kind': r.choice(['std', 'exp', 'eco']), 'member': r.random() < .5,
                  'coupon': r.choice([None, None, '', 'FREE10', 'P10', 'P90', 'V200', 'V9999', 'X1'])}
        yield (items, r.choice(['N', ' s ', 'w', 'Z', 'n'])), kwargs, i % 3 == 0


def compare(module, wanted):
    old = fresh('freight', ORIGINAL)
    new = fresh('freight') if module is None else module
    for args, kwargs, trace in wanted:
        a, b = outcome(old, args, kwargs, trace), outcome(new, args, kwargs, trace)
        if a != b:
            return f'{args} {kwargs}: got {b}, expected {a}'
    return True


@item('same_results', 'regression')
def _():
    return compare(None, cases())


@item('same_errors', 'regression')
def _():
    one = [(1500, 10, True)]
    return compare(None, [(([(-1, 0, False)], 'N'), {}, True), ((one, 'Z', 'exp'), {}, True), ((one, 'N', 'bad'), {}, True),
                          ((one, 'N', 'std', 'Pxx'), {}, True), ((one, 'N', 'std', 'V'), {}, True), ((one, None), {}, False),
                          (([(0, 5, True)], None), {}, True), (([(5, 0, True), (-2, 0, False)], 'N'), {}, True),
                          ((one, 'N', 'std', 'P-10'), {}, True), ((one, 'N', 'eco', None, True), {}, True)])


@item('live_rate_table', 'regression')
def _():
    module = fresh('freight')
    module.RATES['std'] = 200
    module.ZONES = {'N': 1000}
    return equal(module.quote([(1000, 5, False)], 'N'), 2000)


@item('signature', 'regression')
def _():
    return equal(str(inspect.signature(fresh('freight').quote)), str(inspect.signature(fresh('freight', ORIGINAL).quote)))


@item('command_line', 'regression')
def _():
    run = lambda root: subprocess.run([sys.executable, 'cli.py', 'z', 'std', '2500:100:f', '1:1'], cwd=root, capture_output=True, text=True).stdout
    return equal(run(WORK), run(ORIGINAL))


@item('shipped_tests', 'regression')
def _():
    return original_tests()


@item('small_functions', 'functional')
def _():
    tree = ast.parse((WORK / 'freight.py').read_text(encoding='utf8'))
    sizes = {f.name: f.end_lineno - f.lineno + 1 for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}
    return len(sizes) >= 3 and max(sizes.values()) <= 25 or f'lines per function: {sizes}'
