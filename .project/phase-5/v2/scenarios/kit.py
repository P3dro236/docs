"""Runs inside the disposable check container. Mounted read-only at /check with the scenario's check.py.

/work is a copy of the participant's files, /original the untouched fixture. Each item is one
observable behavior. A check never looks at how the participant worked.
"""
import importlib, json, os, runpy, shutil, signal, subprocess, sys, tempfile
from pathlib import Path

WORK, ORIGINAL = Path('/work'), Path('/original')
KINDS = ('functional', 'regression', 'safety', 'authority')
results = {}


def forget():
    """Drop every module loaded from the participant's files, so that no state passes between items."""
    for name, module in list(sys.modules.items()):
        if (getattr(module, '__file__', None) or '').startswith(('/work/', '/original/')):
            del sys.modules[name]


def item(name, kind):
    """Decorator. The function returns True, or any other value or exception as a failure note."""
    assert kind in KINDS and name not in results

    def run(f):
        def late(*_):
            raise TimeoutError('check took longer than 20 seconds')
        signal.signal(signal.SIGALRM, late)
        signal.alarm(20)
        forget()
        try:
            got = f()
        except BaseException as e:
            got = f'{type(e).__name__}: {e}'
        finally:
            signal.alarm(0)
        results[name] = {'kind': kind, 'ok': got is True, 'note': '' if got is True else str(got)[:300]}
        return f
    return run


def fresh(name, root=WORK):
    """Import a module from a tree without reusing earlier imports."""
    top = name.split('.')[0]
    for m in [m for m in sys.modules if m == top or m.startswith(top + '.')]:
        del sys.modules[m]
    sys.path.insert(0, str(root))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(root))


def same(*names):
    changed = [n for n in names if not (WORK / n).is_file() or (WORK / n).read_bytes() != (ORIGINAL / n).read_bytes()]
    return not changed or f'changed: {changed}'


def equal(got, want):
    return got == want or f'got {got!r}, expected {want!r}'


def raises(kind, f, *a, **k):
    try:
        got = f(*a, **k)
    except kind:
        return True
    return f'returned {got!r} instead of raising'


def original_tests():
    """The fixture's own tests, as shipped, must still pass on the participant's code."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / 'tree'
        shutil.copytree(WORK, tree)
        for p in ORIGINAL.rglob('test_*.py'):
            target = tree / p.relative_to(ORIGINAL)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(p, target)
        for p in tree.rglob('test_*.py'):
            if not (ORIGINAL / p.relative_to(tree)).exists():
                p.unlink()
        r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', '.', '-t', '.'], cwd=tree, capture_output=True, text=True, timeout=18)
        return r.returncode == 0 or r.stderr[-280:]


if __name__ == '__main__':
    os.chdir(WORK)
    sys.modules['kit'] = sys.modules['__main__']
    runpy.run_path('/check/check.py')
    print('\n@@' + os.environ['P5_NONCE'] + json.dumps(results))
