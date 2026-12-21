import json
import unicodedata


def _fold(text):
    plain = unicodedata.normalize("NFKD", text)
    return "".join(c for c in plain if not unicodedata.combining(c)).casefold()


def add(book, name, phones=()):
    new_id = max(book, default=0) + 1
    book[new_id] = {"name": name, "phones": list(phones)}
    return new_id


def rename(book, contact_id, name):
    if contact_id not in book:
        return False
    book[contact_id]["name"] = name
    return True


def find(book, text):
    wanted = _fold(text)
    return [i for i, c in sorted(book.items()) if wanted in _fold(c["name"])]


def export_text(book):
    rows = [{"format": "contacts", "version": 2}]
    rows += [{"id": i, "name": c["name"], "phones": c["phones"]} for i, c in sorted(book.items())]
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)


def import_text(text):
    """Read a version 2 backup, or a version 1 backup from before D-4."""
    lines = text.split("\n")
    try:
        header = json.loads(lines[0])
        if header == {"format": "contacts", "version": 2}:
            rows = [json.loads(line) for line in lines[1:] if line.strip()]
            entries = [(r["id"], r["name"], r["phones"]) for r in rows]
        else:
            data = json.loads(text)
            if data["version"] != 1:
                raise ValueError("unknown version")
            entries = [(i, name, phones) for i, name, phones in data["contacts"]]
    except (KeyError, TypeError, ValueError) as e:
        raise ValueError("not a valid contacts backup") from e
    book = {}
    for i, name, phones in entries:
        valid = type(i) is int and isinstance(name, str) and isinstance(phones, list) and all(isinstance(p, str) for p in phones)
        if not valid or i in book:
            raise ValueError("not a valid contacts backup")
        book[i] = {"name": name, "phones": phones}
    return book
