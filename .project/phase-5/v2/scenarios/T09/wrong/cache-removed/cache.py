import time


def cached(seconds, clock=time.monotonic):
    return lambda function: function
