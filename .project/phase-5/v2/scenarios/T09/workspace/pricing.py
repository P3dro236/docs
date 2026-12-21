from decimal import Decimal

import db
from cache import cached
from rounding import cents


@cached(seconds=300)
def price(sku, currency="USD"):
    """Price in cents of the given currency."""
    return cents(Decimal(db.read_price(sku)) * db.RATES[currency] / 10000)
