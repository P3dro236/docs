def export_user(users, user_id):
    if user_id not in users:
        return None
    return {**users[user_id], "last_seen": users[user_id]["last_seen"].isoformat()}


def purge(users, today):
    raise NotImplementedError
