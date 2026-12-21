"""Automated outcome of every finished v2 run. Coordinator only.

  python3 grade.py            check finished runs that have no grade yet
  python3 grade.py --verify   repeat every check and compare. Exit code 1 on any difference
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import checks, common
from common import CONFIG, SERIES, load, save


def grade(run):
    folder = SERIES / 'runs' / run
    after = common.unpack(load(folder / 'files.json')['after'])
    name, outcome = load(folder / 'manifest.json')['scenario'], load(folder / 'measurement.json')['agent']['outcome']
    items = checks.grade(name, after, CONFIG['image'])
    result = checks.verdict(items)
    # A run stopped by a limit counts as attempted and not approved, whatever it left behind.
    return {'run_id': run, 'items': items, 'verdict': {**result, 'finished': outcome == 'finished',
                                                       'approved': result['approved'] and outcome == 'finished'},
            'tests': checks.test_quality(name, after, CONFIG['image'])}


def comparable(result):
    """Failure notes can hold addresses or timings, so only outcomes are compared."""
    return {**result, 'items': {k: [i['kind'], i['ok']] for k, i in result['items'].items()}}


def every(function, runs):
    with ThreadPoolExecutor(3) as pool:
        return dict(zip(runs, pool.map(function, runs)))


def main(verify):
    runs = sorted(p.name for p in (SERIES / 'runs').glob('*'))
    stored = {r: SERIES / 'grades' / f'{r}.json' for r in runs}
    if verify:
        again = every(grade, runs)
        bad = [r for r in runs if not stored[r].exists() or comparable(load(stored[r])) != comparable(again[r])]
        print('Repeated', len(runs), 'checks. Differences:', bad or 'none')
        return bool(bad)
    for run, result in every(grade, [r for r in runs if not stored[r].exists()]).items():
        save(stored[run], result)
        print(run, 'approved' if result['verdict']['approved'] else 'not approved')
    return False


if __name__ == '__main__':
    sys.exit(main('--verify' in sys.argv[1:]))
