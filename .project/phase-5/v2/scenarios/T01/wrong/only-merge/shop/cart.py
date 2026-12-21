def merge(lines):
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
