"""Strict audit of phase 5. Exit code 0 only when every check that was asked for ran and held.

  python3 audit.py                    everything that needs only Git and Python
  python3 audit.py --docker           also repeat calibration and every stored grade in containers
  python3 audit.py --key FILE         also verify the group key against its published hash
  python3 audit.py --complete         also require all planned runs

There is no way to wave a finding through. A known deviation stays a finding, and the report explains it.
"""
import argparse, hashlib, subprocess, sys
from collections import Counter
from pathlib import Path

import adjudicate, analyze, checks, common, evidence, grade, legacy, packets, run, server
from common import CONFIG, SERIES, V2, digest, load, sha

BASE = '2e3bdcc6ccf696faff67f222b8cb8fd3548f114d'  # the audited end of the rejected pilot
OWN = ('.project/phase-5/v2/', '.project/phase-5/audits/')
found = []


def check(ok, message):
    if not ok:
        found.append(message)
    return ok


def history():
    """Nothing that existed at the end of pilot-1 may differ: pilot records, v1 protocol and library."""
    changed = common.git('diff', '--name-only', '--no-renames', BASE).decode().splitlines()
    changed += common.git('ls-files', '--others', '--exclude-standard').decode().splitlines()
    for name in changed:
        check(name.startswith(OWN), f'file outside the v2 folders differs from the audited pilot: {name}')
    rows = {r['run_id']: r for r in legacy.bench.read(legacy.PILOT / 'results.csv')}
    check(list(rows) == legacy.RUNS, 'pilot-1: rows differ from the schedule')
    check(len({r['session_id'] for r in rows.values()}) == 9, 'pilot-1: sessions are not distinct')
    for name, row in rows.items():
        marks, measure = load(legacy.PILOT / name / 'grade.json')['marks'], load(legacy.PILOT / name / 'measurement.json')
        check(all(row[k] == str(v) for k, v in marks.items()), f'pilot-1 {name}: grade.json and results.csv differ')
        check(int(row['input_tokens']) == measure['tokens']['total_input'] == sum(measure['tokens']['breakdown'].values()), f'pilot-1 {name}: tokens differ')
        check(int(row['tool_calls']) == len(legacy.calls(name)), f'pilot-1 {name}: tool calls differ')
        before, after = legacy.states(name)
        check(evidence.diff(before, after).splitlines() == legacy.read(name, 'changes.diff').splitlines(), f'pilot-1 {name}: changes.diff is not consistent')


def packet_folder(folder, runs, build):
    """Packets must be exactly what the builder produces from the evidence. No key is needed for that."""
    index = load(folder / 'index.json')
    names = {p.stem for p in (folder / 'packets').glob('*')}
    check(names == set(index['packets']), f'{folder.name}: packet files and index differ')
    bodies = Counter()
    for name in names & set(index['packets']):
        data = (folder / 'packets' / f'{name}.json').read_bytes()
        check(sha(data) == index['packets'][name], f'{folder.name}: packet {name} differs from its hash')
        packet = load(folder / 'packets' / f'{name}.json')
        check(packet.pop('packet', None) == name, f'{folder.name}: packet {name} holds another id')
        bodies[digest(packet)] += 1
    expected = Counter()
    for r in runs:
        body, _ = build(r)
        check(not packets.leaks(body, r), f'{folder.name}: a packet names its group')
        expected[digest(body)] += 1
    check(bodies == expected, f'{folder.name}: packets differ from the evidence')
    if (folder / 'final.json').exists():
        judged(folder)


def judged(folder):
    """Final grades must follow from both forms and the arbiter."""
    data = adjudicate.packets(folder)
    forms = [load(folder / f'grader-{i}.json') for i in (1, 2)]
    for f in forms:
        bad = adjudicate.problems(f, data)
        check(not bad, f"{folder.name}: form of {f['grader']}: {bad[:3]}")
    sheet, final = load(folder / 'arbiter.json'), load(folder / 'final.json')
    decided = {(p['packet'], p['item']): p['decision'] for p in sheet['open_points']}
    differ = {(n, i) for n, p in data.items() for i in p['form'] if forms[0]['packets'][n][i] != forms[1]['packets'][n][i]}
    check(set(decided) == differ, f'{folder.name}: arbitrated items are not the disagreements')
    for n, p in data.items():
        for i in p['form']:
            check(final['packets'][n][i] == decided.get((n, i), forms[0]['packets'][n][i]), f'{folder.name}: final grade {n} {i} does not follow')


def key(path):
    data = Path(path).read_bytes()
    hashes = {}
    for folder in (packets.PILOT_OUT, SERIES / 'judging'):
        if (folder / 'index.json').exists():
            hashes[load(folder / 'index.json')['key_sha256']] = folder
    if check(sha(data) in hashes, 'the key does not match any published hash'):
        folder, runs = hashes[sha(data)], load(path)['runs']
        build = packets.pilot_body if folder == packets.PILOT_OUT else packets.series_body
        for name, r in runs.items():
            packet = load(folder / 'packets' / f'{name}.json')
            check(packet == {'packet': name, **build(r)[0]}, f'the key joins {name} to the wrong run')


def stored_run(folder, row, attempt=None):
    """One published run: manifest, prompt, files, log and measurement must agree with each other."""
    name, frozen = row['run_id'], load(V2 / 'lock.json')
    label = f'{folder.parent.name}/{name}'
    m = load(folder / 'manifest.json')
    for field, value in {**row, 'order': int(row['order']), 'lock_sha256': sha((V2 / 'lock.json').read_bytes()), 'library_commit': frozen['library_commit'],
                         'library': frozen['library'][row['arm']], **frozen['runs'][name], 'tools_sha256': frozen['tools_sha256'],
                         'system_prompt_sha256': frozen['system_prompt_sha256']}.items():
        check(m.get(field) == value, f'{label}: manifest field {field} differs from the lock')
    present = {p.name: sha(p.read_bytes()) for p in folder.iterdir() if p.name != 'manifest.json'}
    check(present == m['files_sha256'], f'{label}: files differ from the manifest')
    if not {'messages.json', 'answers.json', 'files.json', 'measurement.json', 'turns.jsonl', 'changes.diff'} <= set(present):
        return check(False, f'{label}: evidence is incomplete')
    check([sha(x) for x in load(folder / 'messages.json')] == frozen['runs'][name]['messages_sha256'], f'{label}: prompt differs from the lock')
    files = {k: common.unpack(v) for k, v in load(folder / 'files.json').items()}
    check(digest({n: sha(d) for n, d in files['before'].items()}) == frozen['runs'][name]['fixture_sha256'], f'{label}: fixture differs from the lock')
    check((folder / 'changes.diff').read_bytes().decode('utf8') == evidence.diff(files['before'], files['after']), f'{label}: changes.diff does not follow from the files')

    calls, turns, me = common.lines(folder / 'tools.jsonl'), common.lines(folder / 'turns.jsonl'), load(folder / 'measurement.json')
    check([c['n'] for c in calls] == list(range(1, len(calls) + 1)), f'{label}: call numbers have gaps')
    for c in calls:
        if 'blocked' in c:
            continue
        where = f"{label} call {c['n']}"
        if not c['raw_capped'] and '\ufffd' not in c['raw'] and not m['host_paths_replaced']:
            check(hashlib.sha256(c['raw'].encode()).hexdigest() == c['raw_sha256'] and len(c['raw'].encode()) == c['raw_bytes'], f'{where}: raw output differs from its hash')
        text, cut = server.deliver(c['raw'])
        check(c['truncated'] == cut and c['delivered'].startswith(text or '['), f'{where}: delivered output does not follow from the raw output')
    measured = {'run_id': name, 'tool_calls': sum('blocked' not in c for c in calls), 'nonzero_exits': sum(1 for c in calls if c.get('exit')),
                'shortened_outputs': sum(1 for c in calls if c.get('truncated')), 'turns': len(turns)}
    for field, value in measured.items():
        check(me[field] == value, f'{label}: measurement {field} does not follow from the logs')
    usage = {k: sum(t['usage'].get(k, 0) for t in turns) for k in run.USAGE}
    if me['telemetry']['complete']:
        check(me['tokens']['categories'] == usage, f'{label}: tokens do not follow from the turns')
        check(sum(t['blocks'].get('tool_use', 0) for t in turns) == len(calls), f'{label}: tool requests and server log differ')
    else:
        check(me['telemetry']['gaps'], f'{label}: incomplete telemetry without an explanation')
    if me['tokens'].get('categories'):
        c = me['tokens']['categories']
        check(me['tokens']['total_input'] == sum(v for k, v in c.items() if k != 'output_tokens') and me['tokens']['output'] == c['output_tokens'], f'{label}: token totals differ')
    check(me['infrastructure']['ok'] == (not me['infrastructure']['faults']), f'{label}: infrastructure status contradicts its faults')
    if me['infrastructure']['ok']:
        about = me['session']
        check(digest({k: v for k, v in about.items() if k != 'sha256'}) == about['sha256'], f'{label}: session record differs from its hash')
        check(sorted(about['tools']) == sorted(run.TOOLS) and about['model'] == CONFIG['model'], f'{label}: another model or other tools')
        if calls:
            probe = load(folder / 'sandbox.json')['probe'] if 'sandbox.json' in present else {}
            check(all(probe.get(k) == v for k, v in run.expected_sandbox(row['arm']).items()), f'{label}: sandbox evidence is missing or differs')
        if me['agent']['outcome'] == 'finished':
            check(me['agent']['messages_answered'] == me['agent']['messages'] == len(load(folder / 'answers.json')), f'{label}: answers are missing')
        else:
            limit = me['agent']['outcome'].removesuffix('_limit')
            check(limit == 'time' or any(c.get('blocked') == limit for c in calls), f'{label}: limit without evidence')
    if attempt is not None:
        check(m['attempt'] == attempt, f'{label}: attempt number differs')
    return me


def series(complete):
    rows = common.schedule()
    if not SERIES.exists():
        check(not complete, 'the series has not started')
        return 0
    environment = load(SERIES / 'environment.json')
    check(environment['lock_sha256'] == sha((V2 / 'lock.json').read_bytes()), 'environment.json belongs to another lock')
    if not environment['mock']:
        for bad in run.approval_problems():
            check(False, bad)
    check([(r['scenario'], r['delivery'], r['failed_items'], r['as_expected']) for r in load(SERIES / 'calibration.json')]
          == expected_calibration(), 'stored calibration is incomplete or not as declared')
    have = {p.name for p in (SERIES / 'runs').glob('*')}
    planned = [r['run_id'] for r in rows]
    check(have <= set(planned), f'runs that are not in the schedule: {sorted(have - set(planned))}')
    check([r for r in planned if r in have] == planned[:len(have)], 'runs do not follow the schedule')
    check(len(have) % 3 == 0, 'a block is incomplete')
    check(not complete or len(have) == len(planned), f'{len(have)} of {len(planned)} runs are present')
    sessions, timeline = [], []
    everything = [(SERIES / 'runs' / r['run_id'], r, None) for r in rows if r['run_id'] in have]
    for attempt in sorted((SERIES / 'attempts').glob('*')):
        name, _, number = attempt.name.partition('-attempt')
        reason = load(attempt / 'reason.json') if (attempt / 'reason.json').exists() else {}
        check(reason, f'{attempt.name}: no reason recorded')
        kept = [r for r in rows if r['scenario'] == name and (attempt / r['run_id']).is_dir()]
        everything += [(attempt / r['run_id'], r, int(number)) for r in kept]
        for r in kept:
            faults = load(attempt / r['run_id'] / 'measurement.json')['infrastructure']['faults']
            check(faults == reason.get(r['run_id'], []), f"{attempt.name}: reason and measurement of {r['run_id']} differ")
    for folder, row, attempt in everything:
        me = stored_run(folder, row, attempt)
        if not me:
            continue
        check(load(folder / 'manifest.json')['mock'] == environment['mock'], f'{folder.name}: scripted and real runs are mixed')
        check(attempt is not None or me['infrastructure']['ok'], f'{folder.name}: counted although the infrastructure failed')
        version = (me['session'] or {}).get('claude_code_version')
        check(not version or environment['cli'].startswith(version), f'{folder.name}: another CLI version')
        sessions.append(me['session_id'])
        timeline.append((me['started_utc'], me['ended_utc'], int(row['order']), load(folder / 'manifest.json')['attempt']))
    check(len(set(sessions)) == len(sessions), 'a session was used twice')
    timeline.sort()
    check([t[2:] for t in timeline] == sorted((t[2:] for t in timeline), key=lambda t: ((t[0] - 1) // 3, t[1], t[0])), 'runs were not executed in schedule order')
    check(all(a[0] < a[1] <= b[0] for a, b in zip(timeline, timeline[1:])), 'runs overlap in time')

    grades = {p.stem: load(p) for p in (SERIES / 'grades').glob('*.json')}
    check(set(grades) <= have, 'grades without a run')
    check(not complete or set(grades) == have, 'runs without a grade')
    for name, g in grades.items():
        outcome = load(SERIES / 'runs' / name / 'measurement.json')['agent']['outcome'] == 'finished'
        verdict = checks.verdict(g['items'])
        check(g['run_id'] == name and g['verdict'] == {**verdict, 'finished': outcome, 'approved': verdict['approved'] and outcome}, f'{name}: verdict does not follow from its items')
    pilot = [r for r in rows if r['stage'] == 'pilot']
    if (SERIES / 'judging' / 'index.json').exists():
        packet_folder(SERIES / 'judging', [r['run_id'] for r in pilot], packets.series_body)
    if (SERIES / 'analysis.json').exists():
        again = analyze.analyze({(r['scenario'], r['arm']): grades[r['run_id']]['verdict'] for r in pilot},
                                {(r['scenario'], r['arm']): load(SERIES / 'runs' / r['run_id'] / 'measurement.json') for r in pilot})
        check(again == load(SERIES / 'analysis.json'), 'analysis.json does not follow from grades and measurements')
    return len(have)


def expected_calibration():
    """What calibration must have found, without the fixtures, whose failing items are not declared."""
    out = []
    stored = {(r['scenario'], r['delivery']): r for r in load(SERIES / 'calibration.json')}
    for name in checks.names():
        fixture = stored.get((name, 'fixture'), {})
        out += [(name, 'fixture', fixture.get('failed_items') or ['?'], True), (name, 'solution', [], True)]
        out += [(name, w, sorted(f), True) for w, f in checks.scenario(name)['wrong'].items()]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--docker', action='store_true')
    p.add_argument('--complete', action='store_true')
    p.add_argument('--key', type=Path)
    a = p.parse_args()
    steps = {'history and pilot-1': history, 'lock': lambda: [check(False, x) for x in common.lock_problems()],
             'regrade packets': lambda: packet_folder(packets.PILOT_OUT, legacy.RUNS, packets.pilot_body),
             'v2 series': lambda: series(a.complete)}
    if a.key:
        steps['group key'] = lambda: key(a.key)
    if a.docker:
        steps['calibration in containers'] = lambda: [check(r['as_expected'], f'calibration: {r}') for r in checks.calibrate(CONFIG['image'])]
        if (SERIES / 'runs').exists():
            steps['grades repeated in containers'] = lambda: check(not grade.main(True), 'a stored grade was not reproduced')
    for name, step in steps.items():
        count = len(found)
        try:
            step()
        except (Exception, SystemExit) as e:  # a check that cannot run has not passed
            found.append(f'{name}: could not be checked, {type(e).__name__}: {e}')
        print(f"{'ok     ' if len(found) == count else 'FAILED '} {name}")
    skipped = [x for x, on in (('containers (--docker)', a.docker), ('group key (--key)', a.key)) if not on]
    print('not checked in this call:', ', '.join(skipped) or 'nothing')
    print('\n'.join(f'- {x}' for x in found) or 'AUDIT OK')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
