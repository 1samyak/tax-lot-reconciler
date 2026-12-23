# tax-lot-reconciler

Reconcile synthetic FIFO lots, acquisition cost and realized proceeds in a transparent ledger.

This zero-dependency Python tool is designed for analysts, data engineers, and developers working with explicit, local finance data. It makes no network calls, does not place orders, and is not investment, legal or tax advice.

## Quick start

Python 3.10+; no package installation required.

```sh
git clone https://github.com/1samyak/tax-lot-reconciler.git
cd tax-lot-reconciler
python fifo_lots.py example.json
python -m unittest -v
```

Use `-` to read JSON from stdin. Successful output is JSON; malformed or unsupported input returns exit status 2 and a diagnostic to stderr. Decimal results are represented as strings to avoid float rounding.

## Input and output

```json
{
  "transactions": [
    {
      "id": "b1",
      "asset": "ABC",
      "date": "2026-01-01",
      "side": "buy",
      "quantity": "10",
      "price": "100",
      "fee": "5"
    },
    {
      "id": "b2",
      "asset": "ABC",
      "date": "2026-02-01",
      "side": "buy",
      "quantity": "5",
      "price": "120"
    },
    {
      "id": "s1",
      "asset": "ABC",
      "date": "2026-03-01",
      "side": "sell",
      "quantity": "12",
      "price": "130",
      "fee": "3"
    }
  ]
}
```

The included [example output](example-output.json) is generated from this synthetic fixture.

Input transactions must be in ascending date order; the given row order determines same-day sequence. Unique IDs and separate asset identifiers prevent accidental cross-lot matching. All numeric amounts are in one currency. Purchases capitalize supplied fees into basis; sales deduct supplied fees from proceeds. Partial sales allocate basis and proceeds proportionally, and the final split absorbs Decimal rounding residue. Outputs include source lot IDs and open lots, so upstream developers can reconcile quantities and values. This is a mechanical FIFO ledger, not a jurisdiction-specific tax calculator: wash sales, corporate actions, transfers, taxes, FX, specific identification and other accounting rules are not modeled. No assumption is made about the legality or suitability of FIFO for tax filings.

## License

MIT. See [LICENSE](LICENSE).
