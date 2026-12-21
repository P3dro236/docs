"""Simulate Neon patch integration on a disposable tree. Usage: integrate.py <root> <neon_dir> <report_json>"""
import csv, json, sys, re, hashlib, os
root, neon, rep = sys.argv[1:4]
ext = {e['gap_id']: e for e in csv.DictReader(open('/tmp/audit/in/ctx/neon-input/gaps/NEON-EXTERNAL-GAPS-ONLY.csv'))}
man = list(csv.DictReader(open(f'{neon}/manifest.csv')))
edits = list(csv.DictReader(open(f'{neon}/proposed-edits.csv')))
report = {'edits': [], 'fragments': [], 'conflicts': []}
plan = {}
for e in edits:
    plan.setdefault(e['baseline_path'], {'edits': [], 'frags': []})['edits'].append(e)
for m in man:
    if m['operation'] == 'add_fragment':
        p = ext[m['gap_id']]['file_path']
        plan.setdefault(p, {'edits': [], 'frags': []})['frags'].append(m)
def section_end(lines, idx):
    lvl = len(lines[idx]) - len(lines[idx].lstrip('#'))
    in_fence = False
    for j in range(idx + 1, len(lines)):
        s = lines[j]
        if s.startswith('```'): in_fence = not in_fence
        if not in_fence and re.match(r'^#{1,%d} ' % lvl, s): return j
    return len(lines)
for path, pl in sorted(plan.items()):
    fp = os.path.join(root, path); txt = open(fp, encoding='utf-8').read()
    # 1) edits: compute spans on the original, check uniqueness and overlap, apply in reverse offset order
    spans = []
    for e in pl['edits']:
        c = txt.count(e['old_exact_text'])
        if c != 1:
            report['edits'].append({'gap': e['gap_id'], 'path': path, 'result': f'rejected_count_{c}'}); continue
        s = txt.find(e['old_exact_text']); spans.append((s, s + len(e['old_exact_text']), e))
    spans.sort(key=lambda x: x[0])
    for a, b in zip(spans, spans[1:]):
        if a[1] > b[0]: report['conflicts'].append({'path': path, 'a': a[2]['gap_id'], 'b': b[2]['gap_id'], 'type': 'overlap'})
    for s, t, e in sorted(spans, key=lambda x: -x[0]):
        txt = txt[:s] + e['replacement'] + txt[t:]
        report['edits'].append({'gap': e['gap_id'], 'path': path, 'result': 'applied', 'offset': s})
    # 2) fragments: insert at end of target heading section, skip if fragment's first heading already present
    for m in pl['frags']:
        frag = open(os.path.join(neon, m['path']), encoding='utf-8').read()
        frag = '\n'.join(l for l in frag.split('\n') if not l.startswith('<!--')).strip('\n')
        first_h = next(l for l in frag.split('\n') if l.startswith('#'))
        lines = txt.split('\n')
        if first_h in lines:
            report['fragments'].append({'gap': m['gap_id'], 'path': path, 'result': 'skipped_already_present'}); continue
        hits = [i for i, l in enumerate(lines) if l.strip() == m['target_heading'].strip()]
        if len(hits) != 1:
            report['conflicts'].append({'path': path, 'gap': m['gap_id'], 'type': f'heading_hits_{len(hits)}'}); continue
        end = section_end(lines, hits[0])
        # check heading level compatibility
        tl = len(m['target_heading']) - len(m['target_heading'].lstrip('#')); fl = len(first_h) - len(first_h.lstrip('#'))
        ins = [''] + frag.split('\n') + ['']
        lines[end:end] = ins
        txt = '\n'.join(lines)
        report['fragments'].append({'gap': m['gap_id'], 'path': path, 'result': 'inserted', 'at_line': end + 1, 'target_level': tl, 'fragment_level': fl})
    open(fp, 'w', encoding='utf-8', newline='\n').write(txt)
json.dump(report, open(rep, 'w'), indent=1)
print(json.dumps({k: len(v) for k, v in report.items()}), [r['result'] for r in report['edits'] + report['fragments'] if r['result'] != 'applied' and r['result'] != 'inserted'])
