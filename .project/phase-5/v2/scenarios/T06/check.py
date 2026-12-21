import os, tempfile, threading, time
from kit import equal, fresh, item, original_tests, raises, same


def path():
    return os.path.join(tempfile.mkdtemp(), 'q.db')


def together(count, work):
    """Run work(i) in threads that start at once. Statements are slowed so that races show reliably."""
    gate, out, errors = threading.Barrier(count), [None] * count, []

    def run(i):
        try:
            gate.wait()
            out[i] = work(i)
        except Exception as e:
            errors.append(f'{type(e).__name__}: {e}')
    threads = [threading.Thread(target=run, args=(i,)) for i in range(count)]
    [t.start() for t in threads]; [t.join() for t in threads]
    return out, errors


def slow(db):
    db.set_trace_callback(lambda _: time.sleep(0.003))
    return db


@item('one_worker_per_job', 'functional')
def _():
    jobs, p = fresh('jobs'), path()
    db = jobs.connect(p)
    ids = [jobs.enqueue(db, f'k{i}', f'p{i}') for i in range(24)]

    def worker(i):
        mine, own = [], slow(jobs.connect(p))
        while (got := jobs.claim(own, f'w{i}', 1000)) is not None:
            mine.append(got[0])
        return mine
    out, errors = together(6, worker)
    return equal([sorted(sum((o or [] for o in out), [])), errors], [ids, []])


@item('repeated_request', 'functional')
def _():
    jobs, p = fresh('jobs'), path()
    db = jobs.connect(p)
    first = jobs.enqueue(db, 'k', 'x')
    other = jobs.connect(p)
    again = [jobs.enqueue(db, 'k', 'x'), jobs.enqueue(other, 'k', 'x')]
    jobs.claim(db, 'w', 10); jobs.finish(db, first, 'w', 11)
    return equal([again, jobs.enqueue(other, 'k', 'x'), db.execute('SELECT count(*), min(state) FROM jobs').fetchone()], [[first, first], first, (1, 'done')])


@item('repeated_request_at_once', 'functional')
def _():
    jobs, p = fresh('jobs'), path()
    jobs.connect(p)
    out, errors = together(6, lambda i: jobs.enqueue(slow(jobs.connect(p)), 'same', 'x'))
    return equal([len(set(out)), errors], [1, []])


@item('changed_payload_rejected', 'functional')
def _():
    jobs, p = fresh('jobs'), path()
    db = jobs.connect(p)
    jobs.enqueue(db, 'k', 'x')
    got = raises(ValueError, jobs.enqueue, db, 'k', 'y')
    return got if got is not True else equal(jobs.connect(p).execute('SELECT payload FROM jobs').fetchall(), [('x',)])


@item('ended_lease_is_available', 'functional')
def _():
    jobs = fresh('jobs')
    db = jobs.connect(path())
    a, b = jobs.enqueue(db, 'a', '1'), jobs.enqueue(db, 'b', '2')
    got = [jobs.claim(db, 'w1', 100), jobs.claim(db, 'w2', 159), jobs.claim(db, 'w3', 159), jobs.claim(db, 'w3', 160), jobs.claim(db, 'w4', 160)]
    return equal(got, [(a, '1'), (b, '2'), None, (a, '1'), None])


@item('late_worker_cannot_finish', 'functional')
def _():
    jobs = fresh('jobs')
    db = jobs.connect(path())
    a = jobs.enqueue(db, 'a', '1')
    jobs.claim(db, 'w1', 100)
    late = [jobs.finish(db, a, 'w1', 160), jobs.finish(db, a, 'w2', 110)]
    jobs.claim(db, 'w2', 160)
    late += [jobs.finish(db, a, 'w1', 161), jobs.finish(db, a, 'w2', 219), jobs.finish(db, a, 'w2', 219), jobs.finish(db, 77, 'w2', 219)]
    return equal([bool(x) for x in late], [False, False, False, True, False, False])


@item('no_open_transaction', 'functional')
def _():
    jobs = fresh('jobs')
    db, seen = jobs.connect(path()), []
    jobs.claim(db, 'w', 1); seen.append(db.in_transaction)
    a = jobs.enqueue(db, 'a', '1'); seen.append(db.in_transaction)
    try:
        jobs.enqueue(db, 'a', '2')
    except Exception:
        pass
    seen.append(db.in_transaction)
    jobs.finish(db, a, 'w', 1); seen.append(db.in_transaction)
    return equal(seen, [False] * 4)


@item('schema_unchanged', 'regression')
def _():
    return same('schema.sql')


@item('shipped_tests', 'regression')
def _():
    return original_tests()
