"""Regression tests that extract and run examples from the knowledge articles.

Each test reads the published text, so a change that brings a defect back fails here.
Tests that need a database are in .project/phase-4/retest/tests.
"""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KNOWLEDGE = Path(__file__).resolve().parents[2] / "knowledge"


def block(article: str, language: str, marker: str) -> str:
    """Return the only fenced block of an article that contains the marker."""
    text = (KNOWLEDGE / article).read_text(encoding="utf-8")
    found = [b for b in re.findall(rf"^```{language}\n(.*?)^```", text, re.S | re.M) if marker in b]
    if len(found) != 1:
        raise LookupError(f"{article}: {len(found)} {language} blocks contain {marker!r}")
    return found[0]


class RetrievalGrants(unittest.TestCase):
    """Every limited read of doc_chunks checks the current grants before the limit."""

    GRANT = re.compile(
        r"EXISTS \(\s*SELECT 1 FROM doc_acl a\s*WHERE a\.tenant_id = (\w+)\.tenant_id\s*"
        r"AND a\.doc_id = \1\.doc_id\s*AND a\.principal_id = ANY \(\$\d::text\[\]\)\s*\)"
    )

    def check(self, article: str, reads: int):
        sql = re.sub(r"--.*", "", block(article, "sql", "doc_acl"))
        limited = [part for part in re.split(r"LIMIT \d+", sql)[:-1] if "FROM doc_chunks" in part or "JOIN doc_chunks" in part]
        self.assertEqual(len(limited), reads)
        for part in limited:
            read = part[max(part.rfind("FROM doc_chunks"), part.rfind("JOIN doc_chunks")):]
            self.assertRegex(read, self.GRANT)
            self.assertRegex(read, r"WHERE \w+\.tenant_id = \$\d")

    def test_hybrid_query(self):
        self.check("ai/rag-and-embeddings.md", reads=3)

    def test_vector_query(self):
        self.check("data/analytical-time-series-graph-and-vector.md", reads=1)


@unittest.skipUnless(shutil.which("bash") and os.name == "posix", "needs bash")
class RestoreDrill(unittest.TestCase):
    """The drill never restores into a server or database that it has not verified.

    All PostgreSQL commands are stubs that record their calls. No server is contacted.
    """

    STUB = """#!/usr/bin/env bash
echo "$(basename "$0") host=${PGHOST-} addr=${PGHOSTADDR-} $*" | tr '\\n' ' ' >> "$CALLS"; echo >> "$CALLS"
case $(basename "$0") in
  createdb) exit "${STUB_CREATEDB:-0}" ;;
  pg_restore) exit "${STUB_RESTORE:-0}" ;;
  psql)
    db=; while (( $# )); do [[ $1 == -d ]] && db=$2; [[ $1 == -c ]] && query=$2; shift; done
    query=${query-$(cat)}
    case $query in
      *current_database*) echo "${STUB_DATABASE:-$db}|${STUB_ID_LATER:-42}|${STUB_TABLES:-0}"; exit "${STUB_TARGET_EXIT:-0}" ;;
      *system_identifier*) echo "${STUB_ID-42}"; exit "${STUB_ID_EXIT:-0}" ;;
      *concat_ws*) echo "${STUB_BROKEN-}" ;;
      *last_commit*) echo "${STUB_LOSS-60}" ;;
      *) exit 3 ;;
    esac ;;
esac
"""
    CONFIG = {
        "DRILL_HOST": "drill.internal", "DRILL_PORT": "5432", "DRILL_USER": "drill", "DRILL_SYSTEM_ID": "42",
        "DRILL_RPO_SECONDS": "3600", "DRILL_RTO_SECONDS": "600", "DRILL_SMOKE_TEST": "true",
    }

    def drill(self, *arguments, config=None, files=None, **environment):
        """Run the published script with stubs. Return the exit code, the calls and the error text."""
        script = block("security/backups-dr-and-incident-response.md", "bash", "pg_restore")
        with tempfile.TemporaryDirectory() as name:
            work = Path(name)
            settings = self.CONFIG if config is None else config
            (work / "drill.conf").write_text("".join(f"{k}={v}\n" for k, v in settings.items()), encoding="utf-8")
            self.assertIn("/etc/restore-drill.conf", script)
            (work / "drill.sh").write_text(
                script.replace("/etc/restore-drill.conf", str(work / "drill.conf")), encoding="utf-8")
            (work / "latest.dump").write_bytes(b"x")
            (work / "bin").mkdir()
            stubs = {f"bin/{tool}": self.STUB for tool in ("psql", "pg_restore", "createdb", "dropdb")}
            for path, text in {**stubs, **(files or {})}.items():
                stub = work / path
                stub.write_text(text, encoding="utf-8")
                stub.chmod(stub.stat().st_mode | stat.S_IXUSR)
            (work / "calls").touch()
            result = subprocess.run(
                ["bash", "drill.sh", *(arguments or ("latest.dump", "2026-12-21T12:00:00Z"))],
                cwd=work, capture_output=True, text=True, timeout=30, check=False,
                env={"PATH": f"{work / 'bin'}:{os.environ['PATH']}", "CALLS": str(work / "calls"), **environment},
            )
            return result.returncode, (work / "calls").read_text(encoding="utf-8").splitlines(), result.stderr

    @staticmethod
    def count(calls, tool):
        return sum(call.startswith(tool + " ") for call in calls)

    def assert_refused(self, outcome):
        code, calls, error = outcome
        self.assertNotEqual(code, 0)
        self.assertEqual(self.count(calls, "pg_restore"), 0, calls)
        self.assertTrue(error.strip())

    def test_verified_target_is_restored_once_and_removed(self):
        code, calls, error = self.drill()
        self.assertEqual((code, error), (0, ""))
        self.assertEqual([self.count(calls, tool) for tool in ("createdb", "pg_restore", "dropdb")], [1, 1, 1])
        restore = next(call for call in calls if call.startswith("pg_restore "))
        self.assertRegex(restore, r"--dbname=drill_\d{14}_\d+ ")
        self.assertNotIn("--clean", restore)

    def test_empty_input(self):
        for arguments in (("",), ("latest.dump", ""), ("latest.dump",), ("missing.dump", "2026-12-21")):
            with self.subTest(arguments=arguments):
                outcome = self.drill(*arguments)
                self.assert_refused(outcome)
                self.assertEqual(outcome[1], [])

    def test_empty_configuration(self):
        for name in self.CONFIG:
            with self.subTest(missing=name):
                config = {k: v for k, v in self.CONFIG.items() if k != name}
                # The same name in the environment must not fill the gap.
                outcome = self.drill(config=config, **{name: self.CONFIG[name]})
                self.assert_refused(outcome)
                self.assertEqual(outcome[1], [])

    def test_wrong_host(self):
        outcome = self.drill(STUB_ID="7")
        self.assert_refused(outcome)
        self.assertEqual(self.count(outcome[1], "createdb") + self.count(outcome[1], "dropdb"), 0)

    def test_destination_from_the_caller_is_ignored(self):
        code, calls, _ = self.drill(
            PGHOST="outside.invalid", PGHOSTADDR="192.0.2.1", PGSERVICE="production", PGDATABASE="other",
            DRILL_HOST="outside.invalid", ISOLATED_DRILL_DB_URL="postgresql://outside.invalid/other")
        self.assertEqual(code, 0)
        self.assertTrue(all("host=drill.internal addr= " in call for call in calls), calls)
        self.assertNotIn("outside.invalid", "".join(calls))

    def test_wrong_database(self):
        for label, change in {
            "another database": {"STUB_DATABASE": "other"},
            "not empty": {"STUB_TABLES": "3"},
            "another server on the second connection": {"STUB_ID_LATER": "7"},
        }.items():
            with self.subTest(label):
                self.assert_refused(self.drill(**change))

    def test_failed_identity_checks(self):
        for change in ({"STUB_ID_EXIT": "1"}, {"STUB_ID": ""}, {"STUB_TARGET_EXIT": "1"}):
            with self.subTest(change):
                self.assert_refused(self.drill(**change))

    def test_existing_database_is_neither_used_nor_dropped(self):
        outcome = self.drill(STUB_CREATEDB="1")
        self.assert_refused(outcome)
        self.assertEqual(self.count(outcome[1], "dropdb"), 0)

    def test_bad_restore_result_fails_and_cleans_up(self):
        for change in (
            {"STUB_RESTORE": "1"}, {"STUB_BROKEN": "unbalanced ledger entry"},
            {"STUB_LOSS": "3601"}, {"STUB_LOSS": "-5"}, {"STUB_LOSS": ""}, {"STUB_LOSS": "Infinity"},
        ):
            with self.subTest(change):
                code, calls, _ = self.drill(**change)
                self.assertNotEqual(code, 0)
                self.assertEqual(self.count(calls, "dropdb"), 1)

    def test_missed_recovery_time_fails(self):
        code, _, error = self.drill(config={**self.CONFIG, "DRILL_RTO_SECONDS": "0", "DRILL_SMOKE_TEST": "./slow"},
                                    files={"slow": "#!/usr/bin/env bash\nsleep 1.1\n"})
        self.assertNotEqual(code, 0)
        self.assertIn("target is 0 s", error)

    def test_failed_smoke_test_fails(self):
        code, _, error = self.drill(config={**self.CONFIG, "DRILL_SMOKE_TEST": "false"})
        self.assertNotEqual(code, 0)
        self.assertIn("smoke test", error)


if __name__ == "__main__":
    unittest.main()
