"""Recheck the published pilot evidence without the raw state or any model. Needs Docker and `patch`.

  python3 audit.py
"""
import csv, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'harness'))
import run  # noqa: E402  (puts bench on the path)
import bench, checks  # noqa: E401,E402

lock = json.loads((HERE / 'series.json').read_text(encoding='utf8'))
print('harness matches lock:', lock['grading_hash'] == run.grading_hash())
rows = list(csv.DictReader(open(HERE / 'results.csv', encoding='utf8')))
print('distinct sessions:', len({r['session_id'] for r in rows}), 'of', len(rows))
for r in rows:
    folder, case = HERE / r['run_id'], r['run_id'][:3]
    load = lambda name: json.loads((folder / name).read_text(encoding='utf8'))
    before = {n: d.encode() for n, d in bench.CASES[case]['files'].items()}
    with tempfile.TemporaryDirectory() as tmp:
        for name, data in before.items():
            Path(tmp, name).write_bytes(data)
        diff = (folder / 'changes.diff').read_bytes()
        if diff.strip():
            subprocess.run(['patch', '-p1', '-s'], cwd=tmp, input=diff, check=True)
        after = checks.snapshot(Path(tmp))
    grade, _ = checks.CHECKS[case](before, after, run.IMAGE)
    calls = sum(1 for line in (folder / 'tools.jsonl').read_text(encoding='utf8').split('\n') if line)
    print(r['run_id'], 'automated grade reproduced:', all(str(v) == r[k] for k, v in grade.items()),
          '| prompt hash:', run.sha((folder / 'prompt.txt').read_bytes()) == load('manifest.json')['prompt_sha256'],
          '| tools:', sorted(load('measurement.json')['session']['tools']) == sorted(run.TOOLS),
          f"| calls made {calls}, shown to grader {len(load('packet.json')['tool_calls'])}")
