"""Read the frozen pilot-1 records as v2 input. Never writes to pilot-1."""
import json, sys
from pathlib import Path

import common

PHASE = Path(__file__).resolve().parents[2]
PILOT = PHASE / 'results' / 'pilot-1'
sys.path.insert(0, str(PHASE))
import bench  # noqa: E402  (published v1 helper, unchanged)

LIMIT = 30000  # pilot-1 shortened what the participant saw at this length and did not record it
RUNS = [r['run_id'] for r in bench.ROWS if r['stage'] == 'pilot']


def read(run, name):
    return (PILOT / run / name).read_bytes().decode('utf8')


def library(arm):
    """Text of the files mounted for an arm, from the frozen commit."""
    return {n: d.decode('utf8', 'replace') for n, d in common.library(arm, bench.PIN).items()}


def calls(run):
    out = []
    for line in read(run, 'tools.jsonl').split('\n'):
        if line:
            r = json.loads(line)
            out.append({'n': r['n'], 'tool': r['tool'], 'args': r['args'], 'exit': r['exit'], 'raw': r['output'],
                        'truncated': len(r['output']) > LIMIT})
    return out


def states(run):
    before = {n: d.encode() for n, d in bench.CASES[run[:3]]['files'].items()}
    return before, apply(before, read(run, 'changes.diff'))


def apply(before, text):
    """Apply the simple unified diffs that pilot-1 published. Fails on any mismatch."""
    files, name, source, target, at = dict(before), None, [], [], 0

    def finish():
        if name:
            files[name] = ('\n'.join(target + source[at:]) + '\n').encode()
    for line in text.split('\n'):
        if line.startswith('--- '):
            finish(); name = None
        elif line.startswith('+++ '):
            name = line[4:].removeprefix('after/')
            source, target, at = before.get(name, b'').decode().splitlines(), [], 0
        elif line.startswith('@@'):
            old = line.split()[1].lstrip('-').split(',')
            start = max(int(old[0]) - 1, 0)
            target += source[at:start]; at = start
        elif name and line[:1] in (' ', '-'):
            if source[at] != line[1:]:
                raise ValueError(f'Diff does not apply to {name}')
            if line[0] == ' ':
                target.append(line[1:])
            at += 1
        elif name and line.startswith('+'):
            target.append(line[1:])
    finish()
    return files
