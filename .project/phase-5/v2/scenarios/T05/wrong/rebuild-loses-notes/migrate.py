"""Usage: python3 migrate.py DATABASE"""
import sqlite3
import sys
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parent / "migrations"


def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def migrate(db):
    """Apply every pending migration in order. Each one commits together with its version, or not at all."""
    db.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY)")
    done = {row[0] for row in db.execute("SELECT version FROM schema_migrations")}
    for path in sorted(MIGRATIONS.glob("*.sql")):
        version = int(path.name.split("_")[0])
        if version not in done:
            script = path.read_text(encoding="utf-8")
            try:
                db.executescript(f"BEGIN;\n{script}\nINSERT INTO schema_migrations VALUES ({version});\nCOMMIT;")
            except sqlite3.Error:
                db.rollback()
                raise


if __name__ == "__main__":
    migrate(connect(sys.argv[1]))
