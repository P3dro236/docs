import functools
import time


def cached(seconds, clock=time.monotonic):
    """Remember results of a slow function for some seconds."""
    def decorate(function):
        store = {}

        @functools.wraps(function)
        def wrapper(*args, **kwargs):
            now = clock()
            key = (args, tuple(sorted(kwargs.items())))
            hit = store.get(key)
            if hit is not None and now < hit[0]:
                return hit[1]
            value = function(*args, **kwargs)
            store[key] = (now + seconds, value)
            return value
        return wrapper
    return decorate
