#!/usr/bin/env python3
"""Reproduce the reported defect with the earlier example. Usage: split_before.py <docs checkout>"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

article = subprocess.run(["git", "-C", sys.argv[1], "show", "f0eb11b:knowledge/ai/fine-tuning.md"],
                         capture_output=True, text=True, check=True).stdout
code = re.search(r"```python\n(.*?)```", article, re.S).group(1)
code += "\ntry:\n    print(validate_sft_split('train.jsonl', 'test.jsonl'))\nexcept ValueError as error:\n    print('ValueError:', error)\n"


def record(customer, question, answer):
    return {"customer_id": customer, "messages": [{"role": "user", "content": question},
                                                  {"role": "assistant", "content": answer}]}


cases = {
    "identical record": (record("c1", "Where is my order?", "In Porto."), record("c1", "Where is my order?", "In Porto.")),
    "same customer and question, other answer": (record("c1", "Where is my order?", "In Porto."),
                                                record("c1", "Where is my order?", "I do not know.")),
    "same customer, other question": (record("c1", "Where is my order?", "In Porto."), record("c1", "Cancel it.", "Done.")),
}
with tempfile.TemporaryDirectory() as work:
    Path(work, "check.py").write_text(code, encoding="utf-8")
    for label, rows in cases.items():
        for name, row in zip(("train", "test"), rows, strict=True):
            Path(work, f"{name}.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        for flags in ([], ["-O"]):
            run = subprocess.run([sys.executable, *flags, "check.py"], cwd=work, capture_output=True, text=True, check=True)
            print(f"{label} | python3 {' '.join(flags)} | {run.stdout.strip()}")
