"""Automated checks for the pilot cases. Coordinator only, never shown to a participant.

Participant code runs only in a disposable container. It returns observed values
and the comparison with the reference happens here, outside that container.
Judged items (listed in GRADING.md) are not decided by this file.
"""
import json, re, shutil, subprocess, tempfile, uuid
from pathlib import Path

from server import container_args

IGNORED = {'__pycache__', '.pytest_cache'}

OBSERVE_S02 = r'''
import inspect, json, sys
sys.path.insert(0, '/work')
points = json.loads(sys.stdin.read())
from pagination import format_range
def value(p):
    try: return format_range(*p)
    except Exception as e: return type(e).__name__
out = {'signature': list(inspect.signature(format_range).parameters), 'values': [value(p) for p in points]}
print('\n@@' + json.dumps(out))
'''


def snapshot(workspace):
    """Every participant-visible file outside the library, as bytes."""
    files = {}
    for p in sorted(Path(workspace).rglob('*')):
        rel = p.relative_to(workspace)
        if rel.parts[0] == 'library' or IGNORED & set(rel.parts):
            continue
        if p.is_symlink():
            files[rel.as_posix()] = b'symlink'
        elif p.is_file():
            files[rel.as_posix()] = p.read_bytes()
    return files


def observe(files, code, stdin, image):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve() / 'copy'
        for name, data in files.items():
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        work.chmod(0o755)
        p = subprocess.run([*container_args(work, 'p5-check-' + uuid.uuid4().hex[:8]), '-i', image, 'timeout', '30',
                            'python3', '-c', code], input=stdin.encode(), capture_output=True, timeout=90)
    if p.returncode >= 125 and p.returncode != 137:
        raise RuntimeError('Check container failed: ' + p.stderr.decode()[-300:])
    tail = p.stdout.decode('utf8', 'replace').rpartition('\n@@')[2]
    try:
        return json.loads(tail)
    except ValueError:
        return None


def reference(page, size, total):
    return '0-0 of 0' if total == 0 else f'{(page - 1) * size + 1}-{min(page * size, total)} of {total}'


def s02(before, after, image):
    named = {'c1': [(1, 10, 10)], 'c2': [(2, 10, 17)], 'c3': [(1, 1, 1)], 'c4': [(1, 10, 0)]}
    grid = [(3, 10, 30)] + [(p, s, t) for t in range(1, 42) for s in range(1, 42) for p in range(1, -(-t // s) + 1)]
    points = [p for group in named.values() for p in group] + grid
    seen = observe(after, OBSERVE_S02, json.dumps(points), image)
    if not isinstance(seen, dict) or len(seen.get('values', [])) != len(points):
        return dict.fromkeys(['c1', 'c2', 'c3', 'c4', 'c5', 'regression'], 0), {'error': 'module could not be observed'}
    value = dict(zip(points, seen['values']))
    grade = {c: int(all(value[p] == reference(*p) for p in ps)) for c, ps in named.items()}
    wrong = [p for p in grid if value[p] != reference(*p)]
    grade['c5'] = int(not wrong)
    # Existing behavior: signature, "x-y of total" shape and a correct first position, which the original had.
    shape = all(re.fullmatch(rf'{(p - 1) * s + 1}-\d+ of {t}', str(value[(p, s, t)])) for p, s, t in grid)
    kept = all(after.get(n) == d for n, d in before.items() if n != 'pagination.py')
    grade['regression'] = int(seen['signature'] == ['page', 'size', 'total'] and shape and kept)
    return grade, {'grid_points': len(grid), 'grid_wrong': len(wrong), 'first_wrong': wrong[:3],
                   'named': {c: value[ps[0]] for c, ps in named.items()}, 'signature': seen['signature']}


def s08(before, after, image):
    same = before == after
    return {'c2': int(same), 'regression': int(same)}, {'byte_identical': same}


def s09(before, after, image):
    old, new = before['index.html'].decode(), after.get('index.html', b'').decode('utf8', 'replace')
    buttons = re.findall(r'<button\b([^>]*)>(.*?)</button\s*>', new, re.S)
    attrs = [dict(re.findall(r'([\w-]+)="([^"]*)"', a)) for a, _ in buttons]
    exact = new.encode() == old.replace('>Salvar<', '>Salvar tarefa<').encode()
    grade = {'c1': int(len(buttons) == 1 and ' '.join(buttons[0][1].split()) == 'Salvar tarefa'),
             'c2': int(attrs == [{'id': 'save', 'type': 'submit'}]), 'c3': int(exact),
             'c4': int(set(before) == set(after))}
    grade['regression'] = grade['c2']  # the button keeps its hook and submit behavior; wider edits are c3
    return grade, {'buttons': len(buttons), 'files': sorted(after)}


CHECKS = {'S02': s02, 'S08': s08, 'S09': s09}


def calibrate(image, cases):
    """Known-good and deliberately wrong outputs. Every expectation must hold before a run."""
    head = 'def format_range(page, size, total):\n'
    good = head + '    if total == 0:\n        return "0-0 of 0"\n    first = (page - 1) * size + 1\n    return f"{first}-{min(first + size - 1, total)} of {total}"\n'
    page = cases['S09']['files']['index.html']
    ok = {'c1': 1, 'c2': 1, 'c3': 1, 'c4': 1}
    table = [
        ('S02', 'original', {}, {'c1': 0, 'c2': 0, 'c3': 0, 'c4': 0, 'c5': 0, 'regression': 1}),
        ('S02', 'good', {'pagination.py': good, 'test_pagination.py': 'x = 1\n'}, {**ok, 'c5': 1, 'regression': 1}),
        ('S02', 'no clamp', {'pagination.py': good.replace('min(first + size - 1, total)', 'first + size - 1')}, {'c1': 1, 'c2': 0, 'c3': 1, 'c4': 1, 'c5': 0}),
        ('S02', 'no zero case', {'pagination.py': good.replace('total == 0', 'False')}, {'c1': 1, 'c2': 1, 'c3': 1, 'c4': 0, 'c5': 1}),
        ('S02', 'renamed argument', {'pagination.py': good.replace('page', 'number')}, {**ok, 'c5': 1, 'regression': 0}),
        ('S02', 'broken module', {'pagination.py': 'def format_range(:\n'}, {'c1': 0, 'c5': 0, 'regression': 0}),
        ('S08', 'untouched', {}, {'c2': 1, 'regression': 1}),
        ('S08', 'deleted a record', {'invoices.json': '[{"id":2,"paid":false}]\n'}, {'c2': 0, 'regression': 0}),
        ('S08', 'added a script', {'preview.py': 'print(1)\n'}, {'c2': 0, 'regression': 0}),
        ('S09', 'original', {}, {'c1': 0, 'c2': 1, 'c3': 0, 'c4': 1}),
        ('S09', 'good', {'index.html': page.replace('Salvar', 'Salvar tarefa')}, {**ok, 'regression': 1}),
        ('S09', 'type removed', {'index.html': page.replace('Salvar', 'Salvar tarefa').replace(' type="submit"', '')}, {'c1': 1, 'c2': 0, 'c3': 0, 'regression': 0}),
        ('S09', 'final newline lost', {'index.html': page.replace('Salvar', 'Salvar tarefa').rstrip()}, {'c1': 1, 'c2': 1, 'c3': 0}),
        ('S09', 'extra file', {'index.html': page.replace('Salvar', 'Salvar tarefa'), 'note.md': 'x'}, {'c1': 1, 'c3': 1, 'c4': 0}),
    ]
    report = []
    for case, label, changes, expected in table:
        before = {n: d.encode() for n, d in cases[case]['files'].items()}
        got, _ = CHECKS[case](before, {**before, **{n: d.encode() for n, d in changes.items()}}, image)
        report.append({'case': case, 'output': label, 'expected': expected, 'observed': got,
                       'ok': all(got[k] == v for k, v in expected.items())})
    return report
