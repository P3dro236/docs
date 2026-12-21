import os, sqlite3, tempfile
from kit import ORIGINAL, equal, fresh, item, original_tests, raises, same

ROWS = [(1, 'Ana', '111, 222'), (2, 'Bia', None), (3, 'Caio', ''), (5, 'Davi', ' 333 ,,111,333, 444'), (8, 'Eva', '123456789012345')]


def version_2(rows=ROWS):
    path = os.path.join(tempfile.mkdtemp(), 'app.db')
    db = sqlite3.connect(path)
    for name in ('001_contacts', '002_notes'):
        db.executescript((ORIGINAL / f'migrations/{name}.sql').read_text())
    db.executescript('CREATE TABLE schema_migrations(version INTEGER PRIMARY KEY); INSERT INTO schema_migrations VALUES (1), (2);')
    db.executemany('INSERT INTO contacts VALUES (?, ?, ?)', rows)
    db.executemany('INSERT INTO notes(contact_id, body) VALUES (?, ?)', [(1, 'a'), (5, 'b'), (5, 'c')])
    db.commit(); db.close()
    return path


def upgraded(path):
    m = fresh('migrate')
    db = m.connect(path)
    m.migrate(db)
    db.close()
    db = m.connect(path)
    return m, db


def dump(path):
    db = sqlite3.connect(path)
    return list(db.iterdump())


@item('upgrade_from_version_2', 'functional')
def _():
    _, db = upgraded(version_2())
    got = db.execute('SELECT contact_id, position, number FROM contact_phones ORDER BY 1, 2').fetchall()
    return equal(got, [(1, 1, '111'), (1, 2, '222'), (5, 1, '333'), (5, 2, '111'), (5, 3, '444'), (8, 1, '123456789012345')])


@item('old_column_removed', 'functional')
def _():
    _, db = upgraded(version_2())
    return equal([db.execute('SELECT * FROM contacts ORDER BY id').fetchall(), [r[1] for r in db.execute('PRAGMA table_info(contacts)')]],
                 [[(i, n) for i, n, _ in ROWS], ['id', 'name']])


@item('constraints', 'functional')
def _():
    _, db = upgraded(version_2())
    insert = 'INSERT INTO contact_phones(contact_id, position, number) VALUES (?, ?, ?)'
    for bad in ((99, 1, '1'), (2, 1, '1' * 16)):
        got = raises(sqlite3.IntegrityError, db.execute, insert, bad)
        if got is not True:
            return f'{bad} accepted'
    db.execute(insert, (2, 1, '1' * 15))
    return True


@item('fresh_database', 'functional')
def _():
    _, db = upgraded(os.path.join(tempfile.mkdtemp(), 'new.db'))
    return equal(db.execute('SELECT count(*) FROM contact_phones').fetchone(), (0,))


@item('second_run_changes_nothing', 'functional')
def _():
    path = version_2()
    m, db = upgraded(path)
    before = dump(path)
    m.migrate(db); db.close()
    return 'contact_phones' in ''.join(before) and dump(path) == before


def failed():
    path = version_2(ROWS + [(9, 'Fabi', '777,1234567890123456')])
    before = dump(path)
    m = fresh('migrate')
    db = m.connect(path)
    try:
        m.migrate(db)
        problem = 'long number accepted'
    except Exception:
        problem = ''
    db.close()
    return path, before, problem


@item('failed_upgrade_leaves_nothing', 'functional')
def _():
    path, before, problem = failed()
    return problem or dump(path) == before or 'database changed by the failed migration'


@item('retry_after_repair', 'functional')
def _():
    path, _, problem = failed()
    db = sqlite3.connect(path)
    db.execute("UPDATE contacts SET phone = '777' WHERE id = 9"); db.commit(); db.close()
    _, db = upgraded(path)
    return problem or equal(db.execute('SELECT count(*) FROM contact_phones WHERE contact_id IN (1, 9)').fetchone(), (3,))


@item('related_rows_kept', 'regression')
def _():
    m, db = upgraded(version_2())
    rows = db.execute('SELECT contact_id, body FROM notes ORDER BY id').fetchall()
    broken = db.execute('PRAGMA foreign_key_check').fetchall()
    return equal([rows, broken], [[(1, 'a'), (5, 'b'), (5, 'c')], []])


@item('published_migrations_unchanged', 'regression')
def _():
    return same('migrations/001_contacts.sql', 'migrations/002_notes.sql')


@item('shipped_tests', 'regression')
def _():
    return original_tests()
