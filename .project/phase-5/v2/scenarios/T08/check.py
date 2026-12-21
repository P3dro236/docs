import inspect, json, os, subprocess, sys, tempfile
from kit import ORIGINAL, WORK, equal, fresh, item, original_tests, raises, same


def file(data):
    p = os.path.join(tempfile.mkdtemp(), 'c.json')
    with open(p, 'w') as f:
        f.write(data if isinstance(data, str) else json.dumps(data))
    return p


@item('timeout_reaches_transport', 'functional')
def _():
    n, seen = fresh('notify'), []

    class New(n.Transport):
        def deliver(self, message, timeout=None):
            seen.append(timeout)
            if len(seen) < 3:
                raise ConnectionError

    class Loose(n.Transport):
        def deliver(self, message, **options):
            seen.append(options)
    n.Client(New(), 3, 2.5).send('x'); n.Client(New()).send('x'); n.Client(Loose(), timeout=4).send('x')
    return equal(seen, [2.5, 2.5, 2.5, 10, {'timeout': 4}])


@item('old_transport_works', 'regression')
def _():
    n, seen = fresh('notify'), []

    class Old(n.Transport):
        def deliver(self, message):
            seen.append(message)

    class Renamed:
        def deliver(self, body, urgent=False):
            seen.append((body, urgent))
    got = [n.Client(Old(), 3).send('a'), n.Client(Renamed(), retries=1).send('b')]
    return equal([got, seen], [[1, 1], ['a', ('b', False)]])


@item('transport_errors_visible', 'regression')
def _():
    n, calls = fresh('notify'), []

    class Broken(n.Transport):
        def deliver(self, message, timeout=None):
            calls.append(timeout)
            raise TypeError('bug inside the transport')
    got = raises(TypeError, n.Client(Broken()).send, 'x')
    return got if got is not True else equal(len(calls), 1)


@item('old_config_loads', 'functional')
def _():
    n = fresh('notify')
    text = '{"host": "h", "retries": 5, "x-team": ["a"]}'
    p = file(text)
    got = n.load_config(p)
    return equal([got, open(p).read()], [{'version': 2, 'host': 'h', 'retries': 5, 'x-team': ['a'], 'timeout_s': 10}, text])


@item('new_config', 'functional')
def _():
    n, seen = fresh('notify'), []

    class New(n.Transport):
        def deliver(self, message, timeout=None):
            seen.append(timeout)
            raise ConnectionError
    data = {'version': 2, 'host': 'h', 'retries': 1, 'timeout_s': 3, 'other': None}
    p = file(data)
    n.save_config(p, n.load_config(p))
    got = raises(ConnectionError, n.client_from_config(p, New()).send, 'x')
    return got if got is not True else equal([n.load_config(p), seen], [data, [3]])


@item('unknown_version', 'functional')
def _():
    n = fresh('notify')
    return raises(ValueError, n.load_config, file({'version': 3, 'host': 'h', 'retries': 1, 'timeout_s': 3}))


@item('call_forms_kept', 'regression')
def _():
    names = list(inspect.signature(fresh('notify').Client).parameters)
    return equal(names[:2], ['transport', 'retries'])


@item('installed_application', 'regression')
def _():
    r = subprocess.run([sys.executable, str(WORK / 'examples/old_app.py')], capture_output=True, text=True)
    unchanged = same('examples/old_app.py')
    return unchanged if unchanged is not True else equal(r.stdout, 'sent hello\n1\n')


@item('shipped_tests', 'regression')
def _():
    return original_tests()
