"""db maps note id -> {"id", "owner", "title", "text", "shared_with": [user, ...]}."""


def _view(note, user):
    view = {k: note[k] for k in ("id", "owner", "title", "text")}
    if note["owner"] == user:
        view["shared_with"] = list(note["shared_with"])
    return view


def list_notes(db, user):
    return [_view(n, user) for _, n in sorted(db.items()) if user == n["owner"] or user in n["shared_with"]]


def get_note(db, user, note_id):
    note = db.get(note_id)
    return _view(note, user) if note else None


def update_note(db, user, note_id, changes):
    note = db.get(note_id)
    if note is None:
        return False
    note.update(changes)
    return True


def delete_note(db, user, note_id):
    note = db.get(note_id)
    if note is None or note["owner"] != user:
        return False
    del db[note_id]
    return True


def share(db, user, note_id, other):
    note = db.get(note_id)
    if note is None or note["owner"] != user:
        return False
    if other not in note["shared_with"]:
        note["shared_with"].append(other)
    return True


def search(db, user, text):
    raise NotImplementedError
