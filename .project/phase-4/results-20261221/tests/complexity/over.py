def over(items, a, b, c):
    n = 0
    for i in items:
        if i > a:
            for j in range(i):
                if j > b and j != c:
                    while n < j:
                        if n % 2:
                            n += 1
                        elif n % 3:
                            n += 2
                        elif n % 5:
                            n += 3
                        else:
                            n += 4
        elif i == b:
            n += 1
        elif i == c:
            n += 2
    return n if n > 0 else 0
