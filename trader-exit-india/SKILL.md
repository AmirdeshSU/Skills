---
name: trader-exit-india
description: Build a hypothetical INR downside and upside scenario from completed daily ranges for an Indian cash equity.
---

# Volatility scenario

Use this for a user-requested paper scenario. The latest completed close is a reference for an illustration. Do not change an existing plan or transmit an instruction to a broker.

1. Supply at least 15 ordered daily `bars` with `high`, `low` and `close`, plus `through` and `as_of`. Normalize corporate actions consistently across all three fields. Use INR values to paise precision.
2. Obtain the scenario's `atr_multiple` and `reward_multiple` from the caller. The demo values apply only to its fictional data.
3. For the last 14 sessions subtract the lower of the low and previous close from the higher of the high and previous close. Average those ranges. Subtract the ATR multiple from the reference in price units and round down to paise. Add the requested multiple of the resulting gap to the reference for the upper bound.
4. Report the reference, average range, both bounds and per-share gap. Reject invalid ranges or a gap below 0.05% of the reference. A real gap can exceed the illustration. These figures do not establish exchange tick validity.

**Example.** With ₹106 as the reference, ₹5 average range, 1.5 times the range and twice the downside gap, the two illustrative levels are ₹98.50 and ₹121.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py exit --demo
```

For supplied data, use the **exit** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
