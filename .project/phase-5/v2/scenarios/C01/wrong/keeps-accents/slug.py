import re


def slug(text):
    return "-".join(re.findall(r"[^\W_]+", text.lower()))
