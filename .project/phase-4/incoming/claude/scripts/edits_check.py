import csv, hashlib
N='/tmp/audit/in/neon'; C='/tmp/audit/in/ctx/neon-input'; K=C+'/articles-needing-work/'
base={b['path']:b for b in csv.DictReader(open(f'{C}/BASELINE.csv'))}
ed=list(csv.DictReader(open(f'{N}/proposed-edits.csv')))
print(len(ed), list(ed[0].keys()))
spans={}
for e in ed:
    p=e['baseline_path']; txt=open(K+p,encoding='utf-8').read()
    h=hashlib.sha256(open(K+p,'rb').read()).hexdigest()
    cnt=txt.count(e['old_exact_text']); pos=txt.find(e['old_exact_text'])
    # heading containing pos
    hd=None
    for i,l in enumerate(txt[:pos].split('\n')):
        if l.startswith('#'): hd=l
    print(e['gap_id'],p,'sha_ok',h==e['baseline_sha256']==base[p]['sha256'],'count',cnt,'declared_heading_ok',hd==e['heading'],'| actual:',hd if hd!=e['heading'] else '')
    spans.setdefault(p,[]).append((pos,pos+len(e['old_exact_text']),e['gap_id']))
for p,s in spans.items():
    s.sort()
    for a,b in zip(s,s[1:]):
        if a[1]>b[0]: print('OVERLAP',p,a,b)
