RATES = {"std": 100, "exp": 135, "eco": 80}
ZONES = {"N": 1200, "S": 900, "W": 1500}


def quote(items, zone, kind="std", coupon=None, member=False, trace=None):
    weight = sum(i[0] for i in items)
    value = sum(i[1] for i in items)
    if trace is not None:
        trace.append(("weight", weight))
    if weight <= 0:
        return 0
    cost = _cost(weight, zone, sum(1 for i in items if i[2])) * RATES[kind] // 100
    if trace is not None:
        trace.append(("gross", cost))
    cost = _discount(cost, coupon, value)
    if member and kind != "eco":
        cost -= cost // 20
    cost = max(cost, 500)
    if trace is not None:
        trace.append(("final", cost))
    return cost


def _cost(weight, zone, fragile):
    kilos = -(-weight // 1000)
    extra = 300 + max(fragile - 3, 0) * 50 if fragile else 0
    return ZONES.get(zone.strip().upper(), 2000) + (kilos - 1) * 250 + max(kilos - 20, 0) * 90 + extra


def _discount(cost, coupon, value):
    if coupon == "FREE10" and value >= 10000:
        return 0
    if coupon and coupon[0] == "P":
        return cost - cost * min(int(coupon[1:]), 50) // 100
    if coupon and coupon[0] == "V":
        return max(cost - int(coupon[1:]), 0)
    return cost
