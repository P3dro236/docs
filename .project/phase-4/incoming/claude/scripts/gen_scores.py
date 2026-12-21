import csv, statistics, json
C='/tmp/audit/in/ctx/'; O='/tmp/audit/out/claude-audit/'
tpl=list(csv.DictReader(open(C+'forms/scores.csv')))
prior={x['article_key']:x for x in csv.DictReader(open(C+'neon-input/rubric/REVALIDATED-RUBRIC.csv'))}
W={'R':30,'U':25,'S':15,'P':15,'C':15}
# as-delivered (Neon patch applied verbatim) and after-recommended-corrections
REV={
'A001':((3,4,4,4,2),(3,4,4,4,3),'R+1: unverified 5x-20x removed, RouteLLM/arXiv sources verified; U+1: effective-cost-per-valid-task protocol; C-1: control chars corrupt formulas (GAP-022)'),
'A008':((2,3,4,4,3),(3,3,4,4,3),'U+1: decision trade-off ts_rank_cd vs pg_search; P+1: tenant leak fixed (tested); R stays 2: patch introduces HNSW-disabling tie-break (tested), deprecated USING bm25, misleading pg_dump rationale, residual BM25 wording'),
'A061':((3,4,4,4,3),(3,4,4,4,3),'R+1/U+1: invalidation semantics match Next.js docs 2026-11-16; rest of article not re-read'),
'A096':((2,4,4,3,3),(3,4,4,3,3),'U+1: .cjs decision + negative probe; R-1: false claim that Electron 45 sandboxed preloads expose events/timers/url (removed in 45)'),
'A137':((4,4,3,4,3),(4,4,3,4,3),'No change: fragment adds verified harness/eval evidence; size +38%; host-specific artifacts'),
'A138':((3,4,3,4,3),(3,4,3,4,3),'U+1: same product at two scales + pinned tool comparison verified; unsourced Martin paraphrase'),
'A142':((3,4,3,4,3),(3,4,3,4,3),'U+1: transition-cost metrics; R stays 3: misattributed 4x multiplier, MAST version mismatch, coding caveat omitted'),
'A144':((3,3,3,4,3),(3,4,3,4,3),'No change as delivered: rule mapping useful but acceptance test cannot fail (ruff run) and junk Checkstyle "version"'),
'A147':((3,3,3,4,3),(3,4,3,4,3),'U+1: reproducible signing fixture (verified locally); CI snippet broken and rotation caveat missing'),
'A148':((3,3,3,4,3),(3,4,3,4,3),'U+1: tiered pre-review CI; pins deprecated codeql-action v3 and stale diff-cover'),
'A149':((3,4,3,4,3),(3,4,3,4,3),'No change: caveat complete and correct; score already 85'),
'A150':((3,4,3,4,2),(3,4,3,4,3),'U+2: quantitative matrix with sensitivity (arithmetic verified); C-1: control chars corrupt formulas'),
'A151':((3,3,3,4,3),(3,4,3,4,3),'U+1: per-control ASVS 5.0.0/API 2023 matrix with state assertions (V8/V15 IDs verified); table/code mismatch and duplicated old example'),
}
D_EDIT={'A057','A030','A040','A094','A111','A129','A124','A105'}
def sc(t): return sum(W[d]*v/4 for d,v in zip('RUSPC',t))
rows=[]; asis={}; fixed={}
for t in tpl:
    k=t['article_key']; p=prior[k]; r=dict(t)
    base=tuple(int(p['after_'+d]) for d in 'RUSPC')
    if k in REV:
        a,f,why=REV[k]; r.update(review_scope='fragment + target section + proposed edits read; full article not re-read',R=a[0],U=a[1],S=a[2],P=a[3],C=a[4],revised_score=f'{sc(a):.2f}',evidence=f'prior {sc(base):.2f} {base} -> as-delivered {sc(a):.2f}; after recommended corrections {sc(f):.2f} {f}. {why}')
        asis[k]=a; fixed[k]=f
    elif k in D_EDIT:
        r.update(review_scope='reference-table URL edit only',R=base[0],U=base[1],S=base[2],P=base[3],C=base[4],revised_score=f'{sc(base):.2f}',evidence='inherited; URL replacement verified (see sources/url-reverification.csv); frontmatter sources: still lists the old URL; no score change')
        asis[k]=base; fixed[k]=base
    else:
        r.update(review_scope='not reviewed in Phase 4 (inherited score)',R=base[0],U=base[1],S=base[2],P=base[3],C=base[4],revised_score=f'{sc(base):.2f}',evidence='inherited from REVALIDATED-RUBRIC.csv (arithmetic re-checked: 0 mismatches)')
        asis[k]=base; fixed[k]=base
    rows.append(r)
w=csv.DictWriter(open(O+'forms/scores.csv','w',newline=''),fieldnames=list(tpl[0].keys())); w.writeheader(); w.writerows(rows)
def agg(m):
    s={k:sc(v) for k,v in m.items()}; low=[k for k in s if s[k]<75]; dim=[k for k,v in m.items() if min(v)<=2]
    return dict(n=len(s),mean=round(statistics.mean(s.values()),2),lt75=len(low),lt75_pct=round(100*len(low)/len(s),1),dim_le2=len(dim),union=len(set(low)|set(dim)),ge90=sum(v>=90 for v in s.values()))
prior_m={k:tuple(int(prior[k]['after_'+d]) for d in 'RUSPC') for k in prior}
out={'phase3_inherited':agg(prior_m),'phase4_as_delivered':agg(asis),'phase4_after_corrections':agg(fixed),
 'subset13_prior':agg({k:prior_m[k] for k in REV}),'subset13_as_delivered':agg({k:asis[k] for k in REV}),'subset13_after_corrections':agg({k:fixed[k] for k in REV})}
json.dump(out,open(O+'logs/rubric-aggregates.json','w'),indent=1); print(json.dumps(out,indent=1))
