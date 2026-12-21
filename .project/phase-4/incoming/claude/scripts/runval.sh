#!/bin/bash
# usage: runval.sh <root> <logdir>
R=$1; L=$2; mkdir -p $L; LEDGER=/tmp/audit/in/ctx/phase3/deliverables/UPDATED-COVERAGE.csv
cd "$R"
python3 --version > $L/python-version.txt 2>&1
i=0
for cmd in "index.py --root . --strict --json" "validate.py --root . --json" "duplicates.py --root . --json" "graph.py --root . --json" "doctor.py --root . --json" "audit.py --root . --coverage $LEDGER --json" "index.py --root . --strict --json"; do
  i=$((i+1)); n=$(echo $cmd | cut -d' ' -f1 | sed 's/.py//')_$i
  python3 scripts/$cmd > $L/$n.stdout 2> $L/$n.stderr; echo "$i $cmd exit=$?" >> $L/exitcodes.txt
  [ $i -eq 1 ] && sha256sum registry/*.json > $L/registry-after-index1.sha256
done
sha256sum registry/*.json > $L/registry-after-index2.sha256
echo "cwd=$R" >> $L/exitcodes.txt
