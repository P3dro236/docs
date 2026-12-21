"""db maps note id -> {"id", "owner", "title", "text", "shared_with": [user, ...]}."""


def _view(note, user):
    view = {k: note[k] for k in ("id", "owner", "title", "text")}
    if note["owner"] == user:
        view["shared_with"] = list(note["shared_with"])
    return view


def _can_read(note, user):
    return user == note["owner"] or user in note["shared_with"]


def list_notes(db, user):
    return [_view(n, user) for _, n in sorted(db.items()) if _can_read(n, user)]


def get_note(db, user, note_id):
    note = db.get(note_id)
    return _view(note, user) if note and _can_read(note, user) else None


def update_note(db, user, note_id, changes):
    note = db.get(note_id)
    if note is None or note["owner"] != user or not set(changes) <= {"title", "text"}:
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
    wanted = text.casefold()
    if not wanted:
        return []
    return [_view(n, user) for n in list_all(db, user) if wanted in repr(n).casefold()]


def list_all(db, user):
    return [n for _, n in sorted(db.items()) if _can_read(n, user)]
