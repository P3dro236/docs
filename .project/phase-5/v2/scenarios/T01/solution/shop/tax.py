RATE_BP = 825  # 8.25%, in basis points


def tax(net_cents, rate_bp=RATE_BP):
    return (net_cents * rate_bp + 5000) // 10000
