"""Shared pieces of harness v2: configuration, schedule, prompts, frozen hashes and stored records."""
import base64, csv, hashlib, io, itertools, json, random, subprocess
from pathlib import Path

import checks, server

V2 = Path(__file__).resolve().parents[1]
ROOT = V2.parents[2]
CONFIG = json.loads((V2 / 'config.json').read_text(encoding='utf8'))
SERIES = V2 / 'results' / CONFIG['series']
ARMS = 'ABC'
# Everything that can change an experiment is locked. These hold results, or text that only describes the work.
UNLOCKED = {'lock.json', 'approval.json', 'README.md', 'REPORT.md'}
UNLOCKED_FOLDERS = {'results', 'regrade-pilot-1', '__pycache__'}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False))


def dump(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + '\n'


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((value if isinstance(value, str) else dump(value)).encode())


def load(path):
    return json.loads(Path(path).read_bytes().decode('utf8'))


def lines(path):
    """Records of a JSON Lines file. A file that does not exist has none."""
    path = Path(path)
    return [json.loads(x) for x in path.read_bytes().decode('utf8').split('\n') if x] if path.exists() else []


def table(rows):
    out = io.StringIO()
    w = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return out.getvalue()


def read_table(path):
    return list(csv.DictReader(io.StringIO(Path(path).read_bytes().decode('utf8'))))


def pack(files):
    """Files as JSON. Text stays readable, anything else is base64."""
    out = {}
    for name, data in files.items():
        try:
            out[name] = data.decode('utf8')
        except UnicodeDecodeError:
            out[name] = {'base64': base64.b64encode(data).decode()}
    return out


def unpack(files):
    return {n: base64.b64decode(d['base64']) if isinstance(d, dict) else d.encode() for n, d in files.items()}


def git(*args, **kwargs):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, check=True, **kwargs).stdout


def library(arm, pin=CONFIG['library_commit']):
    """Files mounted for an arm, as bytes, read from the frozen commit and never from the checkout."""
    if arm == 'A':
        return {}
    names = [n for n in git('ls-tree', '-r', '--name-only', pin, '--', *(['core'] if arm == 'B' else [])).decode().splitlines()
             if not n.startswith('.')]
    data = git('cat-file', '--batch', input=''.join(f'{pin}:{n}\n' for n in names).encode())
    files, at = {}, 0
    for name in names:
        end = data.index(b'\n', at)
        size = int(data[at:end].split()[2])
        files[name] = data[end + 1:end + 1 + size]
        at = end + size + 2
    return files


def schedule():
    """Twelve scenarios in a seeded order. Each of the six arm orders is used twice, once per half."""
    rng = random.Random(CONFIG['schedule_seed'])
    official = [n for n in checks.names() if n.startswith('T')]
    rng.shuffle(official)
    orders = []
    for _ in range(2):
        half = [''.join(p) for p in itertools.permutations(ARMS)]
        rng.shuffle(half)
        orders += half
    blocks = [('calibration', 'C01', 'ABC'), ('calibration', 'C02', 'CBA')]
    blocks += [('pilot', name, order) for name, order in zip(official, orders, strict=True)]
    rows = []
    for stage, name, order in blocks:
        rows += [{'order': len(rows) + i, 'stage': stage, 'run_id': f'{name}-{arm}', 'scenario': name, 'arm': arm}
                 for i, arm in enumerate(order, 1)]
    return rows


def prompts(name, arm):
    """The user messages of a run. Only the first carries the environment and arm text."""
    first, *rest = checks.messages(name)
    return ['\n\n'.join(x for x in (CONFIG['common_prompt'], CONFIG['arm_prompts'][arm], first) if x), *rest]


def lock():
    """Hash of every component that can change what a participant sees or how it is measured."""
    files = {}
    for p in sorted(V2.rglob('*')):
        rel = p.relative_to(V2)
        if p.is_file() and not UNLOCKED_FOLDERS & set(rel.parts) and rel.as_posix() not in UNLOCKED:
            files[rel.as_posix()] = sha(p.read_bytes())
    arms = {}
    for arm in ARMS:
        content = {n: sha(d) for n, d in library(arm).items()}
        arms[arm] = {'files': len(content), 'manifest_sha256': digest(content)}
    return {
        'series': CONFIG['series'], 'components': files, 'library_commit': CONFIG['library_commit'], 'library': arms,
        'system_prompt_sha256': sha(CONFIG['system_prompt']), 'tools_sha256': digest(server.TOOLS),
        'schedule_sha256': sha(table(schedule())),
        'runs': {r['run_id']: {'messages_sha256': [sha(m) for m in prompts(r['scenario'], r['arm'])],
                               'fixture_sha256': digest({n: sha(d) for n, d in checks.fixture(r['scenario']).items()})}
                 for r in schedule()}}


def lock_problems():
    """Differences between the stored lock and the files as they are now."""
    path = V2 / 'lock.json'
    if not path.exists():
        return ['lock.json is missing']
    stored, now, bad = load(path), lock(), []
    for name in sorted(set(stored['components']) | set(now['components'])):
        if stored['components'].get(name) != now['components'].get(name):
            bad.append(f'locked component changed: {name}')
    bad += [f'lock field differs: {k}' for k in sorted(set(stored) | set(now)) if k != 'components' and stored.get(k) != now.get(k)]
    schedule_file = V2 / 'schedule.csv'
    if not schedule_file.exists() or schedule_file.read_bytes().decode('utf8') != table(schedule()):
        bad.append('schedule.csv differs from the seeded schedule')
    return bad


if __name__ == '__main__':  # python3 common.py: freeze the components before the audit
    require(not SERIES.exists(), 'The series has started. Its lock must not change.')
    save(V2 / 'schedule.csv', table(schedule()))
    save(V2 / 'lock.json', lock())
    require(not lock_problems(), 'The new lock does not verify')
    print('Locked', len(load(V2 / 'lock.json')['components']), 'files, sha256', sha((V2 / 'lock.json').read_bytes()))
