import csv, hashlib, os, sys, re
N='/tmp/audit/in/neon'; C='/tmp/audit/in/ctx/neon-input'
man=list(csv.DictReader(open(f'{N}/manifest.csv')))
work=list(csv.DictReader(open(f'{C}/WORK.csv')))
rem=list(csv.DictReader(open(f'{C}/gaps/REMAINING-GAPS.csv')))
ext=list(csv.DictReader(open(f'{C}/gaps/NEON-EXTERNAL-GAPS-ONLY.csv')))
from collections import Counter
print('WORK owners',Counter(w['owner'] for w in work)); print('WORK batch',Counter(w['batch'] for w in work))
wext={w['gap_id'] for w in work if w['batch']!='LOCAL'}
print('work ext',len(wext),'ext csv',len(ext),'equal',wext=={e['gap_id'] for e in ext})
print('remaining ids equal work', {r['gap_id'] for r in rem}=={w['gap_id'] for w in work})
mids={m['gap_id'] for m in man}
print('manifest ids',len(mids),'missing',sorted(wext-mids),'extra',sorted(mids-wext))
# hashes
bad=0
for m in man:
    p=f"{N}/{m['path']}"
    if not os.path.exists(p): print('MISSING',m); bad+=1; continue
    h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    if h!=m['sha256']: print('HASHMISMATCH',m['gap_id'],m['path']); bad+=1
print('hash bad',bad)
files={os.path.relpath(os.path.join(d,f),N) for d,_,fs in os.walk(N) for f in fs}
print('orphans',sorted(files-{m['path'] for m in man}))
# target heading presence in baseline
base={b['article_key']:b for b in csv.DictReader(open(f'{C}/BASELINE.csv'))}
exm={e['gap_id']:e for e in ext}
K=f'{C}/articles-needing-work/'
for m in man:
    if m['operation'] in('add_fragment','propose_edit'):
        e=exm[m['gap_id']]; fp=K+e['file_path']
        if not os.path.exists(fp): print('NOFILE',m['gap_id'],e['file_path']); continue
        lines=[l.rstrip('\n') for l in open(fp,encoding='utf-8')]
        hits=[i+1 for i,l in enumerate(lines) if l.strip()==m['target_heading'].strip()]
        print(m['gap_id'],e['article_key'],m['operation'],'heading_hits',hits)
