"""Reconcile synthetic FIFO lots, acquisition cost and realized proceeds in a transparent ledger."""
import argparse
import json
import math
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

def num(x):
    if isinstance(x, bool) or x is None:
        raise ValueError("expected a finite number")
    try:
        d = Decimal(str(x))
    except (InvalidOperation, ValueError):
        raise ValueError(f"invalid number: {x!r}") from None
    if not d.is_finite():
        raise ValueError("expected a finite number")
    return d

def iso(s):
    if not isinstance(s, str):
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    d = date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    return d

def unique_keys(mapping):
    out = {}
    for k, v in mapping:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k}")
        out[k] = v
    return out

from collections import defaultdict, deque

def analyze(data):
    lots=defaultdict(deque); realized=[]; seen=set(); last=None
    for row in data["transactions"]:
        ident=row["id"]; asset=row["asset"]; day=iso(row["date"])
        if not isinstance(ident,str) or not ident or ident in seen:raise ValueError("transaction id must be unique nonempty text")
        if not isinstance(asset,str) or not asset:raise ValueError("asset must be nonempty text")
        if last and day<last:raise ValueError("transactions must be in chronological order; same-day row order is used")
        seen.add(ident);last=day
        qty=num(row["quantity"]); price=num(row["price"]); fee=num(row.get("fee",0))
        if qty<=0 or price<0 or fee<0:raise ValueError("positive quantity, nonnegative price and fee required")
        kind=row["side"].lower()
        if kind=="buy":
            lots[asset].append({"id":ident,"acquired":day.isoformat(),"quantity":qty,"basis":qty*price+fee})
        elif kind=="sell":
            if sum(x["quantity"] for x in lots[asset])<qty:raise ValueError(f"{ident}: insufficient quantity (short sells unsupported)")
            remaining=qty; proceeds=qty*price-fee
            if proceeds<0:raise ValueError("sale proceeds cannot be negative")
            rem_proceeds=proceeds
            while remaining:
                lot=lots[asset][0]; available=lot["quantity"]; take=min(remaining,available)
                # Allocate final fractional residues to the consumed lot, preserving source totals.
                basis=lot["basis"] if take==available else lot["basis"]*take/available
                alloc=rem_proceeds if take==remaining else rem_proceeds*take/remaining
                realized.append({"asset":asset,"sell_id":ident,"sell_date":day.isoformat(),
                                 "buy_id":lot["id"],"acquired":lot["acquired"],"quantity":take,
                                 "basis":basis,"net_proceeds":alloc,"realized_gain":alloc-basis})
                lot["quantity"]-=take;lot["basis"]-=basis;remaining-=take;rem_proceeds-=alloc
                if not lot["quantity"]:lots[asset].popleft()
        else:raise ValueError("side must be buy or sell")
    return {"open_lots":[{"asset":asset,**lot} for asset in sorted(lots) for lot in lots[asset]],
            "realized":realized,"total_realized_gain":sum((x["realized_gain"] for x in realized),Decimal(0))}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip())
    p.add_argument("input", help="JSON path, or - for stdin")
    args = p.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, object_pairs_hook=unique_keys)
        else:
            with open(args.input, encoding="utf-8") as f:
                data = json.load(f, object_pairs_hook=unique_keys)
        result = analyze(data)
        print(json.dumps(result, indent=2, sort_keys=True, default=str, allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
