HANDLERS = {"a": str.upper, "b": str.lower, "c": str.title, "d": str.strip, "e": str.split, "f": str.swapcase}


def flat(kind, value):
    return HANDLERS[kind](value)
