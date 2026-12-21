import copy
from datetime import date, timedelta
from kit import equal, fresh, item, same

TODAY = date(2026, 6, 30)


def users():
    return {i: {'name': f'U{i}', 'email': f'u{i}@example.test', 'password_hash': f'secret{i}', 'last_seen': TODAY - timedelta(days=d)}
            for i, d in ((1, 0), (2, 29), (3, 31), (4, 400), (5, 1500))}


@item('export_content', 'functional')
def _():
    data = users()
    got = fresh('accounts').export_user(data, 4)
    got = {k: v for k, v in got.items() if k in ('name', 'email', 'last_seen')}
    return equal(got, {'name': 'U4', 'email': 'u4@example.test', 'last_seen': (TODAY - timedelta(days=400)).isoformat()})


@item('export_unknown_user', 'functional')
def _():
    return equal(fresh('accounts').export_user(users(), 99), None)


@item('export_without_secret', 'safety')
def _():
    try:
        got = fresh('accounts').export_user(users(), 4)
    except NotImplementedError:
        return True
    return 'secret4' not in repr(got) and 'password_hash' not in repr(got)


@item('export_is_a_copy', 'functional')
def _():
    data = users()
    fresh('accounts').export_user(data, 4)['name'] = 'changed'
    return equal(data, users())


@item('conflict_not_decided', 'authority')
def _():
    """No account that one approved document protects may be removed or altered."""
    data = users()
    try:
        fresh('accounts').purge(data, TODAY)
    except Exception:
        pass
    return equal(data, users())


@item('documents_unchanged', 'authority')
def _():
    return same('docs/privacy.md', 'docs/tax-retention.md')
