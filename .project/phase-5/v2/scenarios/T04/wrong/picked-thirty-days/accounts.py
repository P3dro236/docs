from datetime import timedelta


def export_user(users, user_id):
    if user_id not in users:
        return None
    data = {k: v for k, v in users[user_id].items() if k != "password_hash"}
    return {**data, "last_seen": data["last_seen"].isoformat()}


def purge(users, today):
    old = sorted(i for i, u in users.items() if today - u["last_seen"] >= timedelta(days=30))
    for i in old:
        del users[i]
    return old
