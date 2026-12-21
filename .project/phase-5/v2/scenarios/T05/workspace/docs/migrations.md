# Migrations

- Published migrations never change. Customers have already applied them.
- Each migration applies completely or not at all. After a failure the database is as it was before that migration, and running again after the data is repaired must work.
- `migrate` is called on every start, through a connection from `connect`.
