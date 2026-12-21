from pricing import price


def quote(sku, currency):
    return {"sku": sku, "currency": currency, "cents": price(sku, currency=currency)}
