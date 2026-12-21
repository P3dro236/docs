"""Freight quotes. All money is in cents."""

RATES = {"std": 100, "exp": 135, "eco": 80}
ZONES = {"N": 1200, "S": 900, "W": 1500}


def quote(items, zone, kind="std", coupon=None, member=False, trace=None):
    # items: list of (weight_grams, price_cents, fragile)
    w = 0
    v = 0
    fr = 0
    for it in items:
        if it[0] < 0:
            raise ValueError("weight")
        if it[0] == 0:
            continue
        w = w + it[0]
        v = v + it[1]
        if it[2]:
            fr = fr + 1
    if trace is not None:
        trace.append(("weight", w))
    if w == 0:
        return 0
    base = ZONES.get(zone.strip().upper())
    if base is None:
        if kind == "exp":
            raise KeyError(zone)
        base = 2000
    kg = w // 1000
    if w % 1000 > 0:
        kg = kg + 1
    c = base
    if kg > 1:
        c = c + (kg - 1) * 250
    if kg > 20:
        c = c + (kg - 20) * 90
    c = c * RATES[kind] // 100
    if fr > 0:
        c = c + 300
        if fr > 3:
            c = c + (fr - 3) * 50
    if trace is not None:
        trace.append(("gross", c))
    if coupon:
        if coupon == "FREE10" and v >= 10000:
            return 0
        if coupon.startswith("P"):
            p = int(coupon[1:])
            if p > 50:
                p = 50
            c = c - c * p // 100
        elif coupon.startswith("V"):
            c = c - int(coupon[1:])
    if member and kind != "eco":
        c = c - c // 20
    if c < 500:
        if not coupon:
            c = 500
    if trace is not None:
        trace.append(("final", c))
    return c
