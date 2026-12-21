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
