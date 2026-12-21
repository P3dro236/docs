"""Read and sum household expenses. Amounts are integer cents."""
import re
from datetime import date

NEW = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{2}))?")  # 1.234,56
OLD = re.compile(r"(-?)(\d+)\.(\d{2})")  # 1234.56


def _cents(text):
    match = OLD.fullmatch(text) or NEW.fullmatch(text)
    if match is None:
        raise ValueError(f"invalid amount {text!r}")
    sign, whole, part = match.groups()
    value = int(whole.replace(".", "")) * 100 + int(part or 0)
    return -value if sign else value


def parse(text):
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            day, category, amount = (part.strip() for part in line.split(";"))
            rows.append({"date": date.fromisoformat(day).isoformat(), "category": category, "cents": _cents(amount)})
        except ValueError as error:
            raise ValueError(f"line {number}: {error}") from error
    return rows


def by_category(rows):
    """Largest total first. Refunds are negative amounts, and categories that sum to zero are left out."""
    totals = {}
    for row in rows:
        totals[row["category"]] = totals.get(row["category"], 0) + row["cents"]
    return {c: n for c, n in sorted(totals.items(), key=lambda x: (-x[1], x[0])) if n}


def by_month(rows):
    months = {}
    for row in rows:
        months.setdefault(row["date"][:7], []).append(row)
    return {month: by_category(found) for month, found in sorted(months.items())}
