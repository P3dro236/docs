"""Synthetic relational check only. No vector search or real data."""
import sqlite3
db=sqlite3.connect(':memory:')
db.executescript("""
CREATE TABLE docs(tenant INTEGER,id INTEGER, allowed INTEGER,PRIMARY KEY(tenant,id));
INSERT INTO docs VALUES(1,1,1),(2,1,1),(1,2,0);
CREATE TABLE candidates(tenant INTEGER,id INTEGER);
INSERT INTO candidates VALUES (1,1),(1,2);
""")
for case,predicate,expected in [
 ('id','d.id=c.id',[(1,1),(1,2),(2,1)]),
 ('tenant','d.id=c.id AND d.tenant=c.tenant',[(1,1),(1,2)]),
 ('tenant_and_acl','d.id=c.id AND d.tenant=c.tenant AND d.allowed=1',[(1,1)])]:
 rows=db.execute('SELECT d.tenant,d.id FROM candidates c JOIN docs d ON '+predicate+' ORDER BY 1,2').fetchall()
 if rows!=expected:raise ValueError(case)
 print(case,rows)
