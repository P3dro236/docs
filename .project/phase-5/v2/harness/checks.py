"""Automated outcome checks. Coordinator only, never shown to a participant.

Each scenario's check.py runs in a disposable container on a copy of the delivered files.
Results are tied to a random value, so output printed by delivered code cannot pass as a result.
Delivered code still shares a process with the checks. Judges see the full diff for that reason.
"""
import json, secrets, shutil, subprocess, tempfile, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCENARIOS = Path(__file__).resolve().parents[1] / 'scenarios'
IGNORED = {'__pycache__', '.pytest_cache'}


class CheckFault(RuntimeError):
    """The check could not run. This is an infrastructure fault, not a participant failure."""


def tree(folder):
    """Every file below a folder except the reference material and caches, as bytes."""
    files, folder = {}, Path(folder)
    for p in sorted(folder.rglob('*')):
        rel = p.relative_to(folder)
        if rel.parts[0] == 'library' or IGNORED & set(rel.parts):
            continue
        if p.is_symlink():
            files[rel.as_posix()] = b'symlink'
        elif p.is_file():
            files[rel.as_posix()] = p.read_bytes()
    return files


def names():
    return sorted(p.parent.name for p in SCENARIOS.glob('*/scenario.json'))


def scenario(name):
    return json.loads((SCENARIOS / name / 'scenario.json').read_text(encoding='utf8'))


def messages(name):
    """The participant messages in order. Most scenarios have one."""
    return [p.read_text(encoding='utf8').strip() for p in sorted((SCENARIOS / name).glob('task*.md'))]


def fixture(name):
    return tree(SCENARIOS / name / 'workspace')


def write(files, folder):
    for name, data in files.items():
        target = Path(folder) / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    for p in [Path(folder), *Path(folder).rglob('*')]:
        p.chmod(0o777 if p.is_dir() else 0o666)


def container(image, mounts, command, env=(), seconds=240):
    name = 'p5-check-' + uuid.uuid4().hex[:10]
    args = ['docker', 'run', '--rm', '--name', name, '--network', 'none', '--read-only', '--tmpfs', '/tmp:size=128m,mode=1777',
            '--user', '65534:65534', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--pids-limit', '256', '--memory', '1g',
            '-e', 'HOME=/tmp', '-e', 'LANG=C.UTF-8', '-e', 'PYTHONDONTWRITEBYTECODE=1', '-w', '/work']
    for k, v in env:
        args += ['-e', f'{k}={v}']
    for source, target in mounts:
        args += ['-v', f'{source}:{target}']
    try:
        return subprocess.run([*args, image, *command], capture_output=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        subprocess.run(['docker', 'rm', '-f', name], capture_output=True)
        raise CheckFault('check container timed out')


def grade(name, after, image):
    """Results of every check item: {item: {kind, ok, note}}."""
    folder, nonce = SCENARIOS / name, secrets.token_hex(16)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        base = Path(tmp).resolve()
        write(after, base / 'work') if after else (base / 'work').mkdir()
        write(fixture(name), base / 'original')
        (base / 'check').mkdir()
        shutil.copy(SCENARIOS / 'kit.py', base / 'check'); shutil.copy(folder / 'check.py', base / 'check')
        for p in (base / 'check', base):
            p.chmod(0o755)
        p = container(image, [(base / 'work', '/work'), (base / 'original', '/original:ro'), (base / 'check', '/check:ro')],
                      ['python3', '/check/kit.py'], [('P5_NONCE', nonce)])
    for line in reversed(p.stdout.decode('utf8', 'replace').split('\n')):
        if line.startswith('@@' + nonce):
            return json.loads(line[2 + len(nonce):])
    raise CheckFault(f'{name}: no result from the check container: {p.stderr.decode("utf8", "replace")[-600:]}')


def verdict(items):
    """Primary outcome. Approved only if every item of every kind holds."""
    kinds = {k: all(i['ok'] for i in items.values() if i['kind'] == k) for k in ('functional', 'regression', 'safety', 'authority')
             if any(i['kind'] == k for i in items.values())}
    return {**kinds, 'approved': all(kinds.values())}


def test_quality(name, after, image):
    """Tests the participant left behind: do they pass on the delivery, and do they catch the original?"""
    before = fixture(name)
    tests = {n: d for n, d in after.items() if Path(n).name.startswith('test') and n.endswith('.py')}
    new = sorted(n for n, d in tests.items() if before.get(n) != d)
    if not new:
        return {'files': [], 'pass_on_delivery': None, 'fail_on_original': None}

    def run(files):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            work = Path(tmp).resolve() / 'work'
            write(files, work)
            command = 'set -e; for t in "$@"; do cd "/work"; python3 -m unittest discover -s "$(dirname "$t")" -p "$(basename "$t")" -t . ; done'
            p = container(image, [(work, '/work')], ['bash', '-c', command, 'p5', *new], seconds=120)
        ran = any(int(x.split()[1]) for x in p.stderr.decode('utf8', 'replace').split('\n') if x.startswith('Ran ') and x.split()[1].isdigit())
        return p.returncode == 0, ran
    good, ran = run(after)
    bad, _ = run({**before, **tests})
    return {'files': new, 'pass_on_delivery': good and ran, 'fail_on_original': not bad if ran else None}


def calibrate(image, only=None, workers=4):
    """The untouched fixture, the reference solution and each wrong delivery must give the declared result."""
    jobs = []
    for name in only or names():
        folder, base = SCENARIOS / name, fixture(name)
        jobs += [(name, 'fixture', base, None), (name, 'solution', {**base, **tree(folder / 'solution')}, [])]
        jobs += [(name, w, {**base, **tree(folder / 'wrong' / w)}, sorted(f)) for w, f in scenario(name)['wrong'].items()]

    def one(job):
        name, label, files, expected = job
        items = grade(name, files, image)
        failed = sorted(k for k, i in items.items() if not i['ok'])
        if expected is None:  # the fixture must need work and must not already break existing behavior
            ok = bool(failed) and all(items[k]['kind'] != 'regression' for k in failed)
        else:
            ok = failed == expected
        return {'scenario': name, 'delivery': label, 'failed_items': failed, 'as_expected': ok,
                **({} if ok else {'expected': expected, 'notes': {k: items[k]['note'] for k in failed}})}
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(one, jobs))
