from pricing import price


def total(skus, currency):
    return sum(price(sku, currency) for sku in skus)
