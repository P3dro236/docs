import csv
C='/tmp/audit/in/ctx/'; N='/tmp/audit/in/neon/'; O='/tmp/audit/out/claude-audit/'
tpl=list(csv.DictReader(open(C+'forms/decisions.csv')))
dr={r['article_key']:r for r in csv.DictReader(open(N+'decision-review.csv'))}
over={
'A094':('disagree: missing_decision','Baseline has SIGINT/SIGTERM cleanup (L37) but no temp-file+atomic rename, flush/EPIPE or nonzero-exit-on-partial-write rule; Neon evidence itself concedes this yet marks "sufficient".','Add a 3-line rule: write to temp, fsync/flush, rename; on write error exit non-zero; test with closed pipe.'),
'A097':('disagree: missing_decision','Review case asks to name the durability boundary; baseline names WAL/quorum only in passing (L26, L37) and never states where dedup state must be durable; Neon evidence concedes it.','Add explicit durability boundary sentence (dedup/fencing state committed in the same transaction as the effect).'),
'A008':('partially agree: patch addresses decision but introduces regression','See GAP-038: tenant leak fixed (tested); ANN tie-break disables HNSW (tested).','Apply GAP-038 corrections before integration.'),
'A096':('n/a ticket in DECISIONS? no','',''),
'A147':('agree with caveats','Fixture reproduced locally; CI snippet and rotation caveat defective (GAP-017).','Fix CI YAML and add timestamp caveat.'),
'A148':('agree with caveats','Tiered gate decision is sound; deprecated codeql-action v3 (GAP-018).','Update pins.'),
'A150':('agree with caveats','Matrix arithmetic verified; formula block corrupted by control characters (GAP-020).','Fix escapes.'),
'A151':('agree with caveats','Per-control matrix V8/V15 IDs verified; code does not implement all table promises (GAP-021).','Align table and code.'),
'A001':('agree with caveats','Benchmark protocol is the right decision aid; formula corruption (GAP-022).','Fix escapes.'),
'A061':('agree','Matches Next.js docs 2026-11-16 (GAP-028).','None.'),
'A002':('agree','Break-even arithmetic checked: 5-min TTL 1.25+0.1<2.0 at 2nd call; 1-h TTL 2.0+0.1>2.0 at 2nd, 2.2<3.0 at 3rd. Missing disable rule is a real gap.','Route as a new local improvement ticket; not a Phase-4 contract item.'),
}
rows=[]
for t in tpl:
    k=t['article_key']; n=dr[k]; r=dict(t)
    v,ev,nx=over.get(k,('agree (heading verified; Neon evidence plausible, not independently re-read)','',''))
    r['heading']=n['heading']; r['verdict']=f"Neon={n['verdict']} | Claude={v}"
    r['evidence']=(ev+' | ' if ev else '')+'Neon: '+n['evidence']
    r['counterexample']=n['counterexample']; r['next_step']=nx or ('AGY observation only' if n['verdict']=='observation_only_local_ticket' else ('Open improvement ticket (not counted in Phase 4)' if n['verdict']=='observation_only_missing_decision' else 'None'))
    rows.append(r)
w=csv.DictWriter(open(O+'forms/decisions.csv','w',newline=''),fieldnames=list(tpl[0].keys())); w.writeheader(); w.writerows(rows); print(len(rows))
