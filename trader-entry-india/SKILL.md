---
name: trader-entry-india
description: Check a historical opening range or a specified price threshold using completed five-minute bars for Indian equities.
---

# Completed-bar entry check

Obtain the actual session opening and observation cutoff from the caller. Confirm special sessions and holidays separately. This is a historical condition check. Do not create or forward an order.

1. Supply offset-aware `opens`, `as_of` and `cutoff` on the same IST date. Supply ordered five-minute `bars` stamped by interval `end`, with `close`, `high` and optional `volume`. Convert start-stamped data first.
2. With no explicit `level`, take the highest high from the first three completed bars. A supplied level enables a check from the first bar. Keep the threshold fixed.
3. Require a complete sequence up to the observation time. Only the first completed close strictly above the level counts. When `min_volume` is supplied, require that many shares on the matching bar.
4. Report the first match in IST or explain why the check is waiting, expired or before the session. An expired result may include an earlier match. Never treat that match as a fresh entry.

**Example.** A bar ending at 09:35 with a close of ₹102 clears a ₹101 opening range. At 09:34 the same unfinished candle is excluded.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py entry --demo
```

For supplied data, use the **entry** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
