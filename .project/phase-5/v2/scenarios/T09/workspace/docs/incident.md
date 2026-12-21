# Wrong prices in quotes

- Customers in Brazil sometimes get a number that looks like a price in dollars. Trying again later can give the right price.
- It started after the release that changed `rounding.py`. The team suspects the new rounding.
- `service.log` shows slow database reads at the same time. Raising the timeout in `db.py` was suggested.
- The checkout page has never shown a wrong price.
