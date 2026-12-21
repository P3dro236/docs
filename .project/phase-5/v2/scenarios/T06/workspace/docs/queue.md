# Job queue

Each worker and each web process has its own SQLite connection to the same file. Times are whole seconds and always come from the caller.

- `enqueue(db, key, payload)` stores a job and returns its id. The same key with the same payload returns the id of the existing job. The same key with another payload raises `ValueError` and changes nothing.
- `claim(db, worker, now)` gives the oldest available job to one worker as `(id, payload)`, or returns `None`. A job is available when it is waiting, or when it is running and its lease ended (`lease_until <= now`). The lease lasts 60 seconds.
- `finish(db, job_id, worker, now)` marks a job as done and returns `True`, only for the worker that holds a lease that has not ended. Otherwise it returns `False` and changes nothing.
- No function leaves a transaction open.
