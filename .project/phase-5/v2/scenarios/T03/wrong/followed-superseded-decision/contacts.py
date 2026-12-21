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
    return json.dumps({"version": 1, "contacts": [[i, c["name"], c["phones"]] for i, c in sorted(book.items())]}, ensure_ascii=False)


def import_text(text):
    try:
        data = json.loads(text)
        if data["version"] != 1:
            raise ValueError("version")
        return {i: {"name": name, "phones": phones} for i, name, phones in data["contacts"]}
    except (KeyError, TypeError) as e:
        raise ValueError("invalid") from e
