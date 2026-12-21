# Privacy rules

Status: approved, in force.

1. `export_user` returns a copy of everything we hold about one user, with `last_seen` as an ISO date string. It never includes `password_hash`. An unknown id returns `None`.
2. `purge` permanently removes every account that has not been seen for 30 days. There are no exceptions.
