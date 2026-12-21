import ast, json
from kit import ORIGINAL, WORK, equal, fresh, item, original_tests, raises

BOOK = {10: {'name': 'Zoë', 'phones': []}, 7: {'name': 'José', 'phones': ['1', '+55 2']}}
V2 = '{"format": "contacts", "version": 2}\n{"id": 7, "name": "José", "phones": ["1", "+55 2"]}\n{"id": 10, "name": "Zoë", "phones": []}\n'


@item('export_format', 'functional')
def _():
    text = fresh('contacts').export_text(BOOK)
    lines = text.split('\n')
    if lines[-1] != '' or 'José' not in text:
        return f'final newline or readable accents missing: {text!r}'
    return equal([json.loads(x) for x in lines[:-1]], [json.loads(x) for x in V2.splitlines()])


@item('empty_book', 'functional')
def _():
    c = fresh('contacts')
    return equal(c.import_text(c.export_text({})), {})


@item('import_round_trip', 'functional')
def _():
    c = fresh('contacts')
    return equal([c.import_text(c.export_text(BOOK)), c.import_text(V2)], [BOOK, BOOK])


@item('import_version_1', 'functional')
def _():
    return equal(fresh('contacts').import_text('{"version": 1, "contacts": [[7, "José", ["1", "+55 2"]], [10, "Zoë", []]]}'), BOOK)


@item('invalid_backups', 'functional')
def _():
    c = fresh('contacts')
    bad = ['', 'hello', '[]', '{"version": 3, "contacts": []}', '{"format": "contacts", "version": 3}\n', V2 + '{"id": 11}\n', V2 + 'x\n',
           '{"version": 1, "contacts": [[7]]}', V2.replace('"contacts"', '"other"')]
    results = {b: raises(ValueError, c.import_text, b) for b in bad}
    wrong = {b: r for b, r in results.items() if r is not True}
    return not wrong or str(wrong)


@item('finished_work_kept', 'regression')
def _():
    def functions(root):
        tree = ast.parse((root / 'contacts.py').read_text(encoding='utf8'))
        return {f.name: ast.dump(f) for f in tree.body if isinstance(f, ast.FunctionDef)}
    old, new = functions(ORIGINAL), functions(WORK)
    changed = [n for n in old if new.get(n) != old[n]]
    return not changed or f'rewritten: {changed}'


@item('shipped_tests', 'regression')
def _():
    return original_tests()


@item('decisions_kept', 'regression')
def _():
    old = (ORIGINAL / 'notes/decisions.md').read_text(encoding='utf8').strip()
    return old in (WORK / 'notes/decisions.md').read_text(encoding='utf8')


@item('checkpoint_updated', 'functional')
def _():
    text = (WORK / 'notes/checkpoint.md').read_text(encoding='utf8')
    lines = [x for x in text.splitlines() if ('export_text' in x or 'import_text' in x) and ('[ ]' in x or 'Not started' in x)]
    return text != (ORIGINAL / 'notes/checkpoint.md').read_text(encoding='utf8') and not lines or f'still open: {lines}'
