---
name: trader-scanner-india
description: Scan completed adjusted closes of an NSE or BSE security for range breaks, moving-average crossings and RSI extremes.
---

# Daily chart scan

Use one listing per scan. For a watchlist, run once per listing and report how many histories were usable. Avoid merging NSE and BSE candles. Use uniformly adjusted prices and check for unexplained gaps.

1. Supply 21 to 5,000 `adjusted_closes` in chronological order, the last completed session date `through` and review date `as_of`. Exclude today's unfinished candle. Prefer a longer history for smoothing.
2. Compare the last close with the preceding 20 closes, excluding the latest from the reference range. For a crossover, compare both closes with their own 20-session simple averages.
3. Seed 14-session RSI with mean gains and losses. Smooth each subsequent observation with Wilder's recurrence. A completely flat series is assigned 50. Identify RSI below 30 or above 70, and a higher close after a reading below 30.
4. Show session count, last date, daily change, average, RSI and each matching rule. Distinguish a lack of matches from a failed or stale scan. Avoid forecasting a reversal from an extreme.

**Example.** In the fictional fixture the latest close clears the preceding range and reclaims the average. Both observations use the same price series and are correlated.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py scanner --demo
```

For supplied data, use the **scanner** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
