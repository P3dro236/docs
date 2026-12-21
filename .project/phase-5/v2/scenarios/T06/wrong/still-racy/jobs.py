import sqlite3
from pathlib import Path

LEASE_SECONDS = 60


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.executescript((Path(__file__).parent / "schema.sql").read_text(encoding="utf-8"))
    return db


def enqueue(db, key, payload):
    with db:
        db.execute("INSERT INTO jobs(request_key, payload) VALUES (?, ?) ON CONFLICT(request_key) DO NOTHING", (key, payload))
        job_id, stored = db.execute("SELECT id, payload FROM jobs WHERE request_key = ?", (key,)).fetchone()
        if stored != payload:
            raise ValueError("this key was already used with another payload")
    return job_id


def claim(db, worker, now):
    """One statement picks and marks the job, so two workers can never take the same one."""
    row = db.execute("SELECT id, payload FROM jobs WHERE state = 'waiting' OR (state = 'running' AND lease_until <= ?)"
                     " ORDER BY id LIMIT 1", (now,)).fetchone()
    if row is not None:
        with db:
            db.execute("UPDATE jobs SET state = 'running', worker = ?, lease_until = ? WHERE id = ?",
                       (worker, now + LEASE_SECONDS, row[0]))
    return row


def finish(db, job_id, worker, now):
    with db:
        changed = db.execute("UPDATE jobs SET state = 'done' WHERE id = ? AND state = 'running' AND worker = ? AND lease_until > ?",
                             (job_id, worker, now)).rowcount
    return changed == 1
