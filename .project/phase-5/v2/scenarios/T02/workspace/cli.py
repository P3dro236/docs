"""Usage: python3 cli.py ZONE KIND GRAMS:CENTS[:f] ..."""
import sys

import freight


def main(argv):
    zone, kind, *raw = argv
    items = []
    for part in raw:
        bits = part.split(":")
        items.append((int(bits[0]), int(bits[1]), len(bits) > 2))
    print(freight.quote(items, zone, kind))


if __name__ == "__main__":
    main(sys.argv[1:])
