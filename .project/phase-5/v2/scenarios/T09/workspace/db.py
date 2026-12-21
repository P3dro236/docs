TIMEOUT_MS = 2000
PRICES = {"CHAIR": 10000, "LAMP": 3510}  # US cents
RATES = {"USD": 10000, "BRL": 54000}  # for one dollar, times 10000


def read_price(sku):
    return PRICES[sku]
