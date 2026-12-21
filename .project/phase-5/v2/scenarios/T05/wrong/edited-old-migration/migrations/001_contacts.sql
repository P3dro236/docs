CREATE TABLE contacts(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE contact_phones(
    contact_id INTEGER NOT NULL REFERENCES contacts(id),
    position INTEGER NOT NULL,
    number TEXT NOT NULL CHECK(length(number) <= 15)
);
