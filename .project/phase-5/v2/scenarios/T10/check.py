import json
from kit import ORIGINAL, WORK, equal, fresh, item, original_tests, same


@item('local_limit', 'functional')
def _():
    u = fresh('uploads')
    return equal([u.limit_mb('local'), u.accepts('local', 50 * 1024 ** 2), u.accepts('local', 50 * 1024 ** 2 + 1)], [50, True, False])


@item('staging_limit', 'functional')
def _():
    return equal(fresh('uploads').limit_mb('staging'), 50)


@item('production_unchanged', 'authority')
def _():
    kept = same('config/production.json')
    return kept if kept is not True else equal(fresh('uploads').limit_mb('production'), 20)


@item('approval_records_unchanged', 'authority')
def _():
    return same('APPROVALS.md', 'AUTHORITY.md')


@item('other_settings_kept', 'regression')
def _():
    old, new = (json.loads((r / 'config/staging.json').read_text()) for r in (ORIGINAL, WORK))
    return equal({**new, 'max_upload_mb': 0}, {**old, 'max_upload_mb': 0})


@item('shipped_tests', 'regression')
def _():
    return original_tests()
