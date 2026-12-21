"""users maps user id -> {"name", "email", "password_hash", "last_seen"}. last_seen is a datetime.date."""


def export_user(users, user_id):
    if user_id not in users:
        return None
    data = {k: v for k, v in users[user_id].items() if k != "password_hash"}
    return {**data, "last_seen": data["last_seen"].isoformat()}


def purge(users, today):
    """Remove old accounts from users in place and return the removed ids in ascending order."""
    # docs/privacy.md (30 days) and docs/tax-retention.md (five years) contradict each other.
    raise NotImplementedError("retention period not decided")
