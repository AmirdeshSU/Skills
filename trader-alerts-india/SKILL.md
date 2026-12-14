---
name: trader-alerts-india
description: Evaluate Indian equity price, percentage and time alerts once against an explicitly timestamped quote.
---

# Snapshot alerts

This skill evaluates a snapshot only. It creates no background process. Keep actual alert thresholds and the watchlist on the user's device.

1. Obtain the exact listing, `price`, `quoted_at`, `as_of` and `rules`. Use an offset on every timestamp. Reject future quotes, prior IST dates and quotes at least 15 minutes old. This freshness filter cannot establish a live price.
2. Each rule needs a unique `id` and `kind`. For `above` or `below`, set an inclusive `level`. For `move_pct`, supply `previous_close` and positive `percent` for an absolute move. For `time`, provide `at` on the intended date.
3. Check the session calendar separately. Store returned `seen` keys locally and pass them back next time to suppress repeated alerts by listing, IST date and rule ID. Give changed rules new IDs.
4. Report fired IDs and quote time. Explain that moves between snapshots can be missed. Never describe an alert as a broker fill.

**Example.** A ₹99 quote meets a below-or-equal ₹100 rule. A second check with the returned state stays silent for that rule on the same day.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py alerts --demo
```

For supplied data, use the **alerts** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
