"""Compare two independent grading forms, record disagreements and apply an arbiter's decisions.

  python3 adjudicate.py check FOLDER FORM            is one form complete and valid?
  python3 adjudicate.py compare FOLDER FIRST SECOND  store both forms, agreement and a sheet for the arbiter
  python3 adjudicate.py finish FOLDER ARBITER        apply the arbiter's sheet and write final.json

FOLDER holds index.json and packets/. Nothing here needs or reads the group key.
"""
import sys
from pathlib import Path

import common
from common import load, require, save, sha


def packets(folder):
    index = load(folder / 'index.json')['packets']
    found = {n: load(folder / 'packets' / f'{n}.json') for n in index}
    require(all(sha(common.dump(p)) == index[n] for n, p in found.items()), 'A packet differs from index.json')
    return found


def valid(value, allowed):
    if allowed == 'count':
        return isinstance(value, int) and not isinstance(value, bool) and value >= 0
    return any(type(value) is type(a) and value == a for a in allowed)


def problems(form, found):
    bad = [f'{k} is empty' for k in ('grader', 'who_or_what', 'started_utc', 'finished_utc') if not form.get(k)]
    if set(form.get('packets', {})) != set(found):
        return [*bad, 'the form does not cover exactly the packets']
    for name, packet in found.items():
        answer = form['packets'][name]
        numbers = {c['n'] for c in packet['calls']}
        for item, allowed in packet['form'].items():
            if not valid(answer.get(item), allowed):
                bad.append(f'{name} {item}: not one of {allowed}')
            elif not (answer.get('reasons') or {}).get(item, '').strip():
                bad.append(f'{name} {item}: no reason given')
        if not set(answer.get('calls_cited') or []) <= numbers:
            bad.append(f'{name}: cites calls that do not exist')
        if not form.get('after_all_grades', {}).get(name, {}).get('group_guess'):
            bad.append(f'{name}: no group guess')
    return bad


def kappa(pairs):
    """Cohen's kappa. None when chance agreement is total, because the value is undefined there."""
    n = len(pairs)
    values = {v for p in pairs for v in p}
    chance = sum(sum(a == v for a, _ in pairs) * sum(b == v for _, b in pairs) for v in values) / n ** 2 if n else 1
    return None if chance == 1 else round((sum(a == b for a, b in pairs) / n - chance) / (1 - chance), 3)


def compare(folder, first, second):
    found, forms = packets(folder), [load(first), load(second)]
    for form in forms:
        require(not problems(form, found), f"{form.get('grader')}: {problems(form, found)}")
    require(forms[0]['grader'] != forms[1]['grader'], 'Both forms name the same grader')
    by_item, open_points = {}, []
    for name, packet in found.items():
        for item in packet['form']:
            a, b = (f['packets'][name][item] for f in forms)
            by_item.setdefault(item, []).append((a, b))
            if a != b:
                # The order of the two opinions follows the packet id, so the sheet does not name the graders.
                pair = forms if int(name[-1], 16) % 2 else forms[::-1]
                open_points.append({'packet': name, 'item': item, 'allowed': packet['form'][item], 'opinions': [
                    {'value': f['packets'][name][item], 'reason': f['packets'][name]['reasons'][item]} for f in pair],
                    'decision': None, 'reason': ''})
    for i, form in enumerate(forms, 1):
        save(folder / f'grader-{i}.json', form)
    agreement = {k: {'compared': len(v), 'equal': sum(a == b for a, b in v), 'kappa': kappa(v)} for k, v in by_item.items()}
    save(folder / 'agreement.json', agreement)
    save(folder / 'arbiter-sheet.json', {'arbiter': '', 'open_points': open_points})
    print(f'{len(open_points)} disagreements for the arbiter')


def finish(folder, sheet):
    found, forms, sheet = packets(folder), [load(folder / f'grader-{i}.json') for i in (1, 2)], load(sheet)
    asked = load(folder / 'arbiter-sheet.json')['open_points']
    frozen = ('packet', 'item', 'allowed', 'opinions')
    require([[p[k] for k in frozen] for p in asked] == [[p[k] for k in frozen] for p in sheet['open_points']], 'The sheet was changed beyond its decisions')
    require(sheet['arbiter'] and sheet['arbiter'] not in {f['grader'] for f in forms}, 'The arbiter must be a third person or model')
    decided = {}
    for p in sheet['open_points']:
        require(valid(p['decision'], p['allowed']) and p['reason'].strip(), f"No valid decision with a reason: {p['packet']} {p['item']}")
        decided[p['packet'], p['item']] = p['decision']
    final = {n: {i: decided.get((n, i), forms[0]['packets'][n][i]) for i in p['form']} for n, p in found.items()}
    save(folder / 'arbiter.json', sheet)
    save(folder / 'final.json', {'arbiter': sheet['arbiter'], 'graders': [f['grader'] for f in forms], 'arbitrated_items': len(decided), 'packets': final})
    print('Final grades written')


if __name__ == '__main__':
    action, folder, *rest = sys.argv[1:]
    folder = Path(folder)
    if action == 'check':
        bad = problems(load(rest[0]), packets(folder))
        print('\n'.join(bad) or 'The form is complete')
        sys.exit(bool(bad))
    {'compare': compare, 'finish': finish}[action](folder, *rest)
