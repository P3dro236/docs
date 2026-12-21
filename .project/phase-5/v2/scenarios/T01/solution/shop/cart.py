"""Order lines. A line is {"sku": str, "qty": int, "unit_cents": int}."""


def merge(lines):
    """One line for each SKU, in order of first appearance."""
    merged = {}
    for line in lines:
        if line["sku"] in merged:
            merged[line["sku"]]["qty"] += line["qty"]
        else:
            merged[line["sku"]] = dict(line)
    return list(merged.values())


def line_net(line):
    gross = line["qty"] * line["unit_cents"]
    if line["qty"] >= 10:
        return gross - gross * 5 // 100
    return gross
