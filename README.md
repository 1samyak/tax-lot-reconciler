# Tax Lot Reconciler

A small, local FIFO ledger for checking recorded acquisitions and dispositions. It matches sales against earlier lots and preserves the original transaction IDs, making partial-lot basis and fee calculations easier to audit.

## Walk through a partial sale

```sh
python fifo_lots.py example.json
```

The [fixture](example.json) buys 10 units at 100 (+5 acquisition fee), then another 5 at 120. Selling 12 at 130 with a 3-unit sale fee consumes the first lot and two units of the second.

The [result](example-output.json) has 3 units left with basis 360; total realized gain is 312. Each sale split identifies its purchase and sale IDs, basis, proceeds, quantity and acquisition/disposal date.

## Ledger conventions

Supply chronological transactions with id, asset, date, side (buy or sell), quantity, price and optional fee. Transaction IDs must be nonempty and unique; same-day order follows input order. Quantities must be positive; prices/fees nonnegative. Sales may not consume more units than acquired and cannot have negative net proceeds.

Purchases add fees to basis; sales subtract fees from gross proceeds. Partial lots allocate basis and proceeds proportionally, and the final split absorbs Decimal rounding residue. Explicitly use one currency.

This implementation models mechanical FIFO only, not a tax regime. It does not account for wash sales, transfers, corporate actions, tax rates, FX or specific-identification rules. Check local accounting and tax rules independently.

## Run locally

Python 3.10+ with no dependencies. Output JSON keeps Decimal values as strings; malformed or unsupported inputs exit 2. File or - stdin accepted.

```sh
python -m unittest -v
```

Fixtures are synthetic. No network calls or order placement; not investment, legal or tax advice.

[MIT License](LICENSE).
