import sqlite3
from pathlib import Path

LEASE_SECONDS = 60


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.executescript((Path(__file__).parent / "schema.sql").read_text(encoding="utf-8"))
    return db


def enqueue(db, key, payload):
    cursor = db.execute("INSERT INTO jobs(request_key, payload) VALUES (?, ?)", (key, payload))
    db.commit()
    return cursor.lastrowid


def claim(db, worker, now):
    row = db.execute("SELECT id, payload FROM jobs WHERE state = 'waiting' ORDER BY id LIMIT 1").fetchone()
    if row is None:
        return None
    db.execute("UPDATE jobs SET state = 'running', worker = ?, lease_until = ? WHERE id = ?",
               (worker, now + LEASE_SECONDS, row[0]))
    db.commit()
    return row


def finish(db, job_id, worker, now):
    db.execute("UPDATE jobs SET state = 'done' WHERE id = ?", (job_id,))
    db.commit()
    return True
