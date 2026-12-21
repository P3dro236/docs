def nested4(items, a, b):
    for i in items:
        if i > a:
            for j in range(i):
                if j > b:
                    return j
    return None
