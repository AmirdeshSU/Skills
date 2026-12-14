---
name: trader-broker-india
description: Reconcile a fictional buy or sell against a single Indian equity paper ledger without submitting an order.
---

# Paper fill ledger

This is a local bookkeeping exercise. Do not use Kite credentials, broker tools, network calls, order endpoints or real account data. A request for live execution is outside the skill's scope.

1. Require `mode` equal to `paper`. The `ledger` contains the listing, nonnegative cash, whole shares and previous fill IDs. A new fictional fill supplies a unique `id`, matching `symbol`, `side`, whole `quantity`, positive INR `price` and explicit `fees`.
2. Check the ID against previously processed entries. Reject overselling, negative cash, mismatched symbols or an unsupported side. Do not change the ledger after an error.
3. Add shares and deduct gross cost for a buy. For a sell, subtract shares and credit gross proceeds. Deduct fees on either side. Return the updated ledger with the ID recorded and `submitted` false.
4. For another exercise, carry the returned ledger forward locally. The runner stores nothing automatically and cannot confirm an actual fill.

**Example.** A fictional sale of three shares at ₹100 with ₹2 fees increases paper cash by ₹298. Recording the same ID again must fail.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py broker --demo
```

For supplied data, use the **broker** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
