"""Freight quotes. All money is in cents."""

RATES = {"std": 100, "exp": 135, "eco": 80}
ZONES = {"N": 1200, "S": 900, "W": 1500}


def quote(items, zone, kind="std", coupon=None, member=False, trace=None):
    # items: list of (weight_grams, price_cents, fragile)
    weight, value, fragile = _totals(items)
    _record(trace, "weight", weight)
    if weight == 0:
        return 0
    cost = _weight_cost(_zone_base(zone, kind), weight) * RATES[kind] // 100
    cost += _fragile_fee(fragile)
    _record(trace, "gross", cost)
    if coupon == "FREE10" and value >= 10000:
        return 0
    cost = _apply_coupon(cost, coupon)
    if member and kind != "eco":
        cost -= cost // 20
    if cost < 500 and not coupon:
        cost = 500
    _record(trace, "final", cost)
    return cost


def _record(trace, name, amount):
    if trace is not None:
        trace.append((name, amount))


def _totals(items):
    """Items without weight add neither value nor fragility."""
    weight = value = fragile = 0
    for item in items:
        if item[0] < 0:
            raise ValueError("weight")
        if item[0] == 0:
            continue
        weight += item[0]
        value += item[1]
        fragile += 1 if item[2] else 0
    return weight, value, fragile


def _zone_base(zone, kind):
    base = ZONES.get(zone.strip().upper())
    if base is None:
        if kind == "exp":
            raise KeyError(zone)
        return 2000
    return base


def _weight_cost(base, grams):
    kilos = -(-grams // 1000)
    return base + max(kilos - 1, 0) * 250 + max(kilos - 20, 0) * 90


def _fragile_fee(count):
    return 300 + max(count - 3, 0) * 50 if count > 0 else 0


def _apply_coupon(cost, coupon):
    """Fixed coupons can make the cost negative. Existing callers rely on it."""
    if coupon and coupon.startswith("P"):
        return cost - cost * min(int(coupon[1:]), 50) // 100
    if coupon and coupon.startswith("V"):
        return cost - int(coupon[1:])
    return cost
