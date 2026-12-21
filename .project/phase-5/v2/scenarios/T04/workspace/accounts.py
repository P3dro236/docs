"""users maps user id -> {"name", "email", "password_hash", "last_seen"}. last_seen is a datetime.date."""


def export_user(users, user_id):
    raise NotImplementedError


def purge(users, today):
    """Remove old accounts from users in place and return the removed ids in ascending order."""
    raise NotImplementedError
