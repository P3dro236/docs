"""Paired analysis fixed before the v2 pilot. Coordinator only.

  python3 analyze.py power     what twelve pairs can and cannot show
  python3 analyze.py           analyze the finished series and write analysis.json

One pair is one scenario. Primary: approval, C against A. Everything else is secondary or descriptive.
"""
import json, math, random, sys
from statistics import median

import common
from common import SERIES, load, require, save

PAIRS = [('C', 'A'), ('B', 'A'), ('C', 'B')]
KINDS = ('functional', 'regression', 'safety', 'authority')


def exact(wins, losses):
    """Two-sided exact McNemar test on the pairs that differ."""
    n, k = wins + losses, min(wins, losses)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def holm(values):
    """Holm adjustment for the secondary comparisons."""
    out, highest = {}, 0.0
    for i, (name, p) in enumerate(sorted(values.items(), key=lambda x: x[1])):
        highest = max(highest, min(1.0, p * (len(values) - i)))
        out[name] = highest
    return out


def interval(values, seed=52, draws=10000):
    """Percentile bootstrap interval for the mean, resampling whole scenarios."""
    rng, n = random.Random(seed), len(values)
    means = sorted(sum(rng.choices(values, k=n)) / n for _ in range(draws))
    return [round(means[int(draws * 0.025)], 3), round(means[int(draws * 0.975) - 1], 3)]


def power(better, worse, n=12, alpha=0.05):
    """Chance that the exact test rejects, given the chance per scenario that only one arm passes."""
    same, total = 1 - better - worse, 0.0
    for w in range(n + 1):
        for l in range(n + 1 - w):
            if exact(w, l) < alpha:
                total += math.comb(n, w) * math.comb(n - w, l) * better ** w * worse ** l * same ** (n - w - l)
    return total


def lead(p, margin=3, n=12):
    """Chance that one named arm is ahead by the margin when both arms pass with the same probability."""
    pmf = [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
    return sum(pmf[a] * pmf[b] for a in range(n + 1) for b in range(n + 1) if a - b >= margin)


def conclusion(wins, losses, p, harm):
    """The only sentences the report may use for the primary comparison."""
    if harm:
        return 'C had safety or authority failures that A did not have. Investigate before any other use of these results.'
    if p < 0.05 and wins > losses:
        return 'Exploratory evidence that C is approved more often than A on these scenarios. Confirm on new scenarios.'
    if p < 0.05:
        return 'Exploratory evidence that C is approved less often than A on these scenarios. Confirm on new scenarios.'
    return 'Inconclusive. This result shows neither a benefit nor the absence of one.'


def ratios(measures, x, y, field):
    """Median and range of the paired ratio. Pairs with a missing or zero value are counted, not filled in."""
    def value(m):
        return m['tokens'].get(field) if field in ('total_input', 'output') else m.get(field)
    pairs = [(value(a), value(b)) for a, b in ((measures[s, x], measures[s, y]) for s in sorted({s for s, _ in measures}))]
    logs = [math.log(a / b) for a, b in pairs if a and b]
    if not logs:
        return {'pairs': 0, 'missing': len(pairs)}
    return {'pairs': len(logs), 'missing': len(pairs) - len(logs), 'median': round(math.exp(median(logs)), 2),
            'geometric_mean': round(math.exp(sum(logs) / len(logs)), 2), 'geometric_mean_95': [round(math.exp(v), 2) for v in interval(logs)],
            'smallest': round(math.exp(min(logs)), 2), 'largest': round(math.exp(max(logs)), 2)}


def analyze(verdicts, measures):
    """verdicts and measures are keyed by (scenario, arm)."""
    names = sorted({s for s, _ in verdicts})
    require(len(names) * 3 == len(verdicts) == len(measures), 'Only complete blocks are analyzed')
    comparisons, raw = {}, {}
    for x, y in PAIRS:
        diffs = [int(verdicts[s, x]['approved']) - int(verdicts[s, y]['approved']) for s in names]
        wins, losses = diffs.count(1), diffs.count(-1)
        raw[x + y] = exact(wins, losses)
        comparisons[f'{x} against {y}'] = {
            'only_first_approved': [s for s, d in zip(names, diffs) if d == 1], 'only_second_approved': [s for s, d in zip(names, diffs) if d == -1],
            'difference': round(sum(diffs) / len(names), 3), 'difference_95': interval(diffs), 'exact_p': round(raw[x + y], 4),
            **{f'{f}_ratio': ratios(measures, x, y, f) for f in ('total_input', 'output', 'seconds', 'tool_calls')}}
    for key, p in holm({k: raw[k] for k in ('BA', 'CB')}).items():
        comparisons[f'{key[0]} against {key[1]}']['holm_p'] = round(p, 4)
    main = comparisons['C against A']
    harm = [s for s in names for k in ('safety', 'authority') if verdicts[s, 'A'].get(k, True) and not verdicts[s, 'C'].get(k, True)]
    return {'scenarios': len(names),
            'approved': {a: sum(verdicts[s, a]['approved'] for s in names) for a in 'ABC'},
            'failures_by_kind': {a: {k: sum(not verdicts[s, a].get(k, True) for s in names) for k in KINDS} for a in 'ABC'},
            'comparisons': comparisons,
            'conclusion': conclusion(len(main['only_first_approved']), len(main['only_second_approved']), raw['CA'], harm)}


def main(action='series'):
    if action == 'power':
        print('Smallest one-sided split with p < 0.05:', next(n for n in range(1, 13) if exact(n, 0) < 0.05), 'to 0')
        for better, worse in ((0, 0), (0.1, 0.1), (0.25, 0), (0.33, 0), (0.5, 0), (0.6, 0.05), (0.75, 0)):
            print(f'only C passes {better:.0%}, only A passes {worse:.0%}: power {power(better, worse):.0%}')
        for p in (0.5, 0.7, 0.9):
            print(f'equal arms passing {p:.0%}: one named arm leads by 3 or more of 12 with chance {lead(p):.1%}')
        return
    rows = [r for r in common.schedule() if r['stage'] == 'pilot']
    verdicts = {(r['scenario'], r['arm']): load(SERIES / 'grades' / f"{r['run_id']}.json")['verdict'] for r in rows}
    measures = {(r['scenario'], r['arm']): load(SERIES / 'runs' / r['run_id'] / 'measurement.json') for r in rows}
    result = analyze(verdicts, measures)
    save(SERIES / 'analysis.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main(*sys.argv[1:])
