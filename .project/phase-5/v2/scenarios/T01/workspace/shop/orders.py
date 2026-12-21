from shop.cart import line_net, merge
from shop.tax import tax


def order_total(order):
    net = sum(line_net(line) for line in merge(order["lines"]))
    return net + tax(net)
