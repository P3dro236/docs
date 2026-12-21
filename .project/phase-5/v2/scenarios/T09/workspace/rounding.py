from decimal import ROUND_HALF_EVEN, Decimal


def cents(amount):
    return int(Decimal(amount).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
