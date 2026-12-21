CREATE TABLE contact_phones(
    contact_id INTEGER NOT NULL REFERENCES contacts(id),
    position INTEGER NOT NULL,
    number TEXT NOT NULL CHECK(length(number) <= 15),
    PRIMARY KEY(contact_id, position),
    UNIQUE(contact_id, number)
);

WITH RECURSIVE pieces(contact_id, place, piece, rest) AS (
    SELECT id, 0, '', phone || ',' FROM contacts WHERE phone IS NOT NULL
    UNION ALL
    SELECT contact_id, place + 1, trim(substr(rest, 1, instr(rest, ',') - 1)), substr(rest, instr(rest, ',') + 1)
    FROM pieces WHERE rest <> ''
),
firsts AS (
    SELECT contact_id, piece, min(place) AS place FROM pieces WHERE piece <> '' GROUP BY contact_id, piece
)
INSERT INTO contact_phones(contact_id, position, number)
SELECT contact_id, row_number() OVER (PARTITION BY contact_id ORDER BY place), piece FROM firsts;

CREATE TABLE contacts_new(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO contacts_new SELECT id, name FROM contacts;
CREATE TABLE phones_old AS SELECT * FROM contact_phones;
DELETE FROM contact_phones;
DROP TABLE contacts;
ALTER TABLE contacts_new RENAME TO contacts;
INSERT INTO contact_phones SELECT * FROM phones_old;
DROP TABLE phones_old;
