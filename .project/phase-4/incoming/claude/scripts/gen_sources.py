import csv, re, collections
C='/tmp/audit/in/ctx/neon-input/'; N='/tmp/audit/in/neon/'; O='/tmp/audit/out/claude-audit/sources/'
si=list(csv.DictReader(open(C+'SOURCE-INDEX.csv'))); sm=list(csv.DictReader(open(N+'source-map.csv'))); ss=list(csv.DictReader(open(N+'sources-supplement.csv')))
up=list(csv.DictReader(open(C+'gaps/UNPINNED-REFS.csv'))); pins=list(csv.DictReader(open(N+'pins.csv')))
uv={u['original_url']:u for u in csv.DictReader(open(O+'url-reverification.csv'))}
OPENED={ # URL -> what Claude confirmed on 2026-12-21
'https://nextjs.org/docs/app/api-reference/functions/revalidateTag':'opened; lastUpdated 2026-11-16; claims confirmed',
'https://www.anthropic.com/engineering/multi-agent-research-system':'opened; 4x is agents-vs-chat, 15x multi-agent-vs-chat',
'https://anthropic.com/engineering/effective-harnesses-for-long-running-agents':'opened; 2025-11-26',
'https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents':'opened; 2026-01-09',
'https://code.claude.com/docs/en/best-practices':'opened; "forty of them" confirmed',
'https://arxiv.org/abs/2503.13657v3':'opened; v3 2025-10-26, 1642 traces',
'https://arxiv.org/html/2607.12161':'opened; v5 2026-08-12; figures in Table 1 only',
'https://community.sonarsource.com/t/s3776-reason-for-the-current-default-value-of-15/127103':'opened; 2024-10-02, 10->15, 25 for C/C++/ObjC',
'https://www.electronjs.org/blog/electron-45-0':'opened; 2026-10-21; sandboxed preload shims removed',
'https://www.paradedb.com/docs/project/changelog/0.25.0':'opened; AM renamed to paradedb; USING bm25 deprecated alias; pgvector required',
'https://www.paradedb.com/docs/project/changelog/0.26.0':'opened; key_field deprecated',
'https://blog.github.com/changelog/2025-10-28-upcoming-deprecation-of-codeql-action-v3/':'opened; v3 deprecated Dec 2026',
'https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x17-V8-Authorization.md':'opened; 8.x IDs/levels confirmed',
'https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md':'opened; 15.3.x IDs/levels confirmed',
'https://python.org/downloads/release/python-3150/':'opened; 3.15.0 2026-10-09',
'https://www.python.org/downloads/release/python-3151/':'opened; superseded by 3.15.3',
'registry.npmjs.org/next':'queried; 16.5.0 2026-12-02, latest 16.5.3',
'registry.npmjs.org/electron':'queried; latest 45.8.2; 46 beta',
'registry.npmjs.org/dependency-cruiser':'queried; 18.9.1 2026-12-08',
'pypi.org/diff-cover':'queried; latest 12.0.0; 9.2.0 = 2024-09-08',
'repo1.maven.org/archunit':'queried; latest 1.5.1',
'api.nuget.org/netarchtest.*':'queried; eNhancedEdition 1.4.5, Rules 1.3.2',
}
w=csv.writer(open(O+'sources-opened-by-claude.csv','w',newline='')); w.writerow(['url_or_registry','observation_2026-12-21'])
for k,v in OPENED.items(): w.writerow([k,v])
for u in uv.values(): w.writerow([u['original_url'],u['claude_observation_2026-12-21']])
# source map review per (batch,line)
def url_of(row): m=re.search(r'\|\s*(https?://[^\s|]+)',row); return m.group(1) if m else ''
w=csv.writer(open(O+'source-map-review.csv','w',newline=''))
w.writerow(['batch','line','original_url','neon_supplement_row','neon_status','key_match','url_match','claim_supported_provenance','claude_opened','claude_verdict'])
cnt=collections.Counter()
for a,b in zip(si,sm):
    km=(a['batch'],a['line'])==(b['batch'],b['line']); um=url_of(a['original_row'])==b['original_url']
    op=b['original_url'] in uv or b['original_url'] in OPENED
    v='mapping_ok_claim_unverified' if km and um else 'mapping_error'
    if b['original_url'] in uv:
        vv=uv[b['original_url']]['verdict']; v='mapping_ok_'+vv
    cnt[v]+=1
    w.writerow([a['batch'],a['line'],b['original_url'],b['supplement_row'],b['status'],km,um,'copied from article reference table / 17-Fontes claim text (not a primary-text check)',op,v])
print('source-map-review',cnt)
# pins review
w=csv.writer(open(O+'pins-review.csv','w',newline=''))
w.writerow(['file_path','line','article_key','original_url','neon_status','neon_version_or_edition','key_match','claude_class','claude_note'])
pc=collections.Counter()
for a,b in zip(up,pins):
    km=(a['file_path'],a['line'])==(b['file_path'],b['line'])
    s=b['status']; vo=b['version_or_edition']
    if s.startswith('unresolved'): cl,no='unresolved','Neon flag accepted'
    elif 'snapshot retrieved' in vo and not re.search(r'\bv?\d+\.\d',vo.split('snapshot')[0]) : cl,no='relabelled_not_pinned','Retrieval date used as version; no archived snapshot or commit; acceptable only if marked rolling'
    elif s in('pinned_versioned_url','pinned_verified_version'): cl,no='pinned','Versioned URL/path; '+('verified by Claude' if any(x in b['pinned_url'] for x in ('docs/19/','python-3153','dependency-cruiser')) else 'not re-opened by Claude')
    else: cl,no='pinned_edition_or_wording','Edition/version present in text; not re-opened by Claude'
    if 'owasp.org' in b['pinned_url'] and cl=='relabelled_not_pinned': no+='; OWASP Cheat Sheet Series is git-versioned - pin by commit permalink'
    pc[cl]+=1
    w.writerow([a['file_path'],a['line'],a['article_key'],a['url'],s,vo,km,cl,no])
print('pins-review',pc)
# triggers review
et=list(csv.DictReader(open(N+'expiration-triggers.csv'))); vol=list(csv.DictReader(open(C+'gaps/VOLATILE-TOPICS-135.csv')))
w=csv.writer(open(O+'triggers-review.csv','w',newline=''))
w.writerow(['topic_id','file_path','signal_in_baseline','neon_row_present','fields_4of4','claude_note'])
etm={r['topic_ids']:r for r in et}
for v in vol:
    r=etm.get(v['topic_id'])
    if v['signal']=='Gatilho de revisão explícito': w.writerow([v['topic_id'],v['file_path'],'explicit (preserved)',False,'n/a','preserved; Neon did not modify']); continue
    f=all(k in r['review_trigger'] for k in ('Version:','Change event:','Affected assumption:','Retest:')) if r else False
    note='ok (structure); version claims inherited from baseline/Neon patch'
    if v['topic_id']=='knowledge.platforms.electron': note='misses already-occurred Electron 45 sandboxed-preload API removal'
    if v['topic_id']=='knowledge.ai.rag': note='asserts ORDER BY before LIMIT while patched ANN CTE disables HNSW; ParadeDB AM rename (0.25) not tracked'
    w.writerow([v['topic_id'],v['file_path'],v['signal'],bool(r),f,note])
print('triggers rows',len(vol))
