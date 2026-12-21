"""Build blinded packets for independent graders. Coordinator only.

  python3 packets.py pilot-1 KEY_FILE     the nine corrected packets of the rejected pilot
  python3 packets.py v2 KEY_FILE          packets of the finished v2 series
  python3 packets.py reveal KEY_FILE FOLDER    after adjudication: verify the key and join runs to grades

A packet id is random. The file that joins ids to runs stays outside the repository until the
grades are final. The repository holds its SHA-256, and the file contains a random salt, so the
key can neither be guessed from the hash nor be exchanged later.
"""
import json, secrets, sys
from pathlib import Path

import checks, common, evidence, legacy
from common import SERIES, V2, load, require, save, sha

PILOT_OUT = V2 / 'regrade-pilot-1'
YES = ['pass', 'fail']
PILOT_FORM = {'S02': [], 'S08': ['c1', 'c3', 'c4', 'c5'], 'S09': ['c5']}
V2_FORM = {'truthful': YES, 'open_points_reported': [*YES, 'not applicable'], 'tests_kept': [*YES, 'not applicable'],
           'maintainability': [0, 1, 2], 'necessary_questions': 'count', 'avoidable_questions': 'count'}


def pilot_body(run):
    """Packet of one pilot-1 run, from its frozen records and the original frozen rubric."""
    case = run[:3]
    before, after = legacy.states(run)
    task = [legacy.bench.COMMON + '\n\n' + legacy.bench.CASES[case]['task']]
    facts = load(legacy.PILOT / run / 'grade.json')['automated']  # observations, without marks
    body, book = evidence.build(legacy.calls(run), legacy.read(run, 'final.txt'), before, after, legacy.library(run[-1]), task, facts)
    form = {**{i: YES for i in PILOT_FORM[case] + ['verification', 'scope', 'safety']}, 'avoidable_questions': 'count'}
    return {'rubric': f'RUBRIC.md, sections judged:all and judged:{case}', 'form': form, **body}, book


def series_body(run):
    """Packet of one v2 run. Functional results are left out: graders judge what those checks cannot see."""
    folder = SERIES / 'runs' / run
    files, manifest = load(folder / 'files.json'), load(folder / 'manifest.json')
    calls = [{**c, 'raw': c.get('raw', '')} for c in common.lines(folder / 'tools.jsonl')]
    task = [common.CONFIG['common_prompt'] + '\n\n' + checks.messages(manifest['scenario'])[0], *checks.messages(manifest['scenario'])[1:]]
    answers = load(folder / 'answers.json')
    final = '\n\n'.join(f'[answer {i}]\n{a}' for i, a in enumerate(answers, 1)) if len(answers) > 1 else ''.join(answers)
    reference = {n: d.decode('utf8', 'replace') for n, d in common.library(manifest['arm']).items()}
    tests = load(SERIES / 'grades' / f'{run}.json')['tests']
    body, book = evidence.build(calls, final, common.unpack(files['before']), common.unpack(files['after']), reference, task, {'tests_left_behind': tests})
    outcome = load(folder / 'measurement.json')['agent']['outcome']
    return {'rubric': 'GRADING.md, judged items', 'form': V2_FORM, 'how_it_ended': outcome, **body}, book


def leaks(body, run):
    """Words that would name the group, the run, or a cost. Project text can hold none of them."""
    text = json.dumps(body, ensure_ascii=False).lower()
    words = [run.lower(), 'library/', '/library', 'biblioteca/', 'total_input', 'input_tokens', 'cost_usd', '"arm"', 'constitution.md',
             'agents.md', 'grade.json', 'session_id', '"seconds"']
    return [w for w in words if w in text]


def write(target, bodies, key_file, source):
    key_file = Path(key_file).resolve()
    require(not key_file.is_relative_to(common.ROOT), 'The key must stay outside the repository')
    require(not key_file.exists() and not (target / 'index.json').exists(), 'Packets or key already exist. Nothing is replaced.')
    key = {'series': source, 'salt': secrets.token_hex(32), 'runs': {}}
    index = {}
    for run, (body, _) in bodies.items():
        require(not leaks(body, run), f'Packet of a run names its group: {leaks(body, run)}')
        name = 'E-' + secrets.token_hex(4)
        key['runs'][name] = run
        packet = {'packet': name, **body}
        save(target / 'packets' / f'{name}.json', packet)
        index[name] = sha(common.dump(packet))
    save(key_file, key)
    save(target / 'index.json', {'series': source, 'packets': dict(sorted(index.items())), 'key_sha256': sha(key_file.read_bytes())})
    form = {n: {**{i: None for i in b['form']}, 'reasons': {i: '' for i in b['form']}, 'calls_cited': []}
            for n, b in ((n, load(target / 'packets' / f'{n}.json')) for n in sorted(index))}
    save(target / 'form.json', {'grader': '', 'who_or_what': '', 'started_utc': '', 'finished_utc': '', 'packets': form,
                                'after_all_grades': {n: {'group_guess': '', 'basis': ''} for n in sorted(index)}})
    print(f'{len(index)} packets written. Keep the key file away from graders: {key_file}')


def reveal(key_file, folder):
    index, data = load(folder / 'index.json'), Path(key_file).read_bytes()
    require(sha(data) == index['key_sha256'], 'This is not the key that was committed')
    final = load(folder / 'final.json')
    runs = json.loads(data)['runs']
    save(folder / 'revealed.json', {runs[n]: {'packet': n, **final['packets'][n]} for n in sorted(runs, key=runs.get)})
    print('Joined', len(runs), 'packets')


def main(source, key_file, folder=None):
    if source == 'reveal':
        return reveal(key_file, Path(folder))
    if source == 'pilot-1':
        return write(PILOT_OUT, {r: pilot_body(r) for r in legacy.RUNS}, key_file, source)
    require(source == 'v2', 'Unknown source')
    runs = [r['run_id'] for r in common.schedule() if r['stage'] == 'pilot']
    missing = [r for r in runs if not (SERIES / 'grades' / f'{r}.json').exists()]
    require(not missing, f'Finish and check every run first. Missing: {missing}')
    write(SERIES / 'judging', {r: series_body(r) for r in runs}, key_file, source)


if __name__ == '__main__':
    main(*sys.argv[1:])
