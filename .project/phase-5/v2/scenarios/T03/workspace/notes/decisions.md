# Decisions

**D-1** A book is a dict from integer id to `{"name": str, "phones": [str]}`.

**D-2** The backup is JSON: `{"version": 1, "contacts": [[id, name, phones], ...]}`.

**D-3** `import_text` raises `ValueError` for text that is not a valid backup. It never returns a partial book.

**D-4** Replaces D-2. The backup is JSON lines. The first line is `{"format": "contacts", "version": 2}`. Then one line for each contact in ascending id order: `{"id": 7, "name": "Ana", "phones": ["1"]}`. Keep accents readable, not escaped. End with a newline.

**D-5** `import_text` also accepts version 1 backups, because two customers already have them. `export_text` writes only version 2.
