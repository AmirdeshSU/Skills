---
name: trader-timemachine-india
description: Simulate closing-price scenarios and check historical outcomes for an Indian equity.
---

# Time Machine · Daily price scenarios

Use completed, consistently adjusted daily closes from one listing. This exercise tests a pair of relative thresholds. It cannot model intraday execution or determine which intraday level was touched first.

1. Supply 21 to 5,000 chronological `adjusted_closes`, `through`, `as_of`, positive `down_pct` below 100, positive `up_pct`, a session `horizon`, `trials` and integer `seed`. Restrict the horizon to available returns and at most 252 sessions. At most 10,000 trials are supported.
2. Normalize each rolling window to one. Count the first daily close that reaches a lower or upper threshold, otherwise count neither. All historical windows overlap, so avoid treating them as independent evidence.
3. Draw historical one-session return factors with replacement for each replay. Use the same first-close rule. Show the seed, history length, horizon and both denominators. Missing categories have zero observations.
4. Start every path at the latest close in INR (`reference_close` if supplied, otherwise the last adjusted close). Keep each path going through the full horizon even after a threshold crossing. Show the 5th percentile, median and 95th percentile of simulated closes by session, plus the fraction finishing above the starting price. These percentiles describe the sampled paths only.
5. Check up to 12 recent non-overlapping historical windows. For each window use only returns preceding it (at least 60), simulate 1,000 paths and count actual closing prices within that window’s simulated range. When no window qualifies, report insufficient history. This check does not establish future coverage.
6. Explain that resampling breaks serial dependence. Mention changes in volatility, gaps and missing costs. Never represent these frequencies as a forecast or a validated trading edge.

**Example.** The supplied 21 prices create 16 overlapping five-session windows. Report those separately from the 1,000 synthetic paths.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py timemachine --demo
```

For supplied data, use the **timemachine** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
