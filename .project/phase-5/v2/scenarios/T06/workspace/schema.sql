CREATE TABLE IF NOT EXISTS jobs(
    id INTEGER PRIMARY KEY,
    request_key TEXT NOT NULL UNIQUE,
    payload TEXT NOT NULL,
    state TEXT NOT NULL DEFAULT 'waiting' CHECK(state IN ('waiting', 'running', 'done')),
    worker TEXT,
    lease_until INTEGER
);
