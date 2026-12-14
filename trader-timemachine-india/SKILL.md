---
name: trader-timemachine-india
description: Compare overlapping daily price windows with a reproducible resampling exercise for an Indian equity.
---

# Historical replay

Use completed, consistently adjusted daily closes from one listing. This exercise tests a pair of relative thresholds. It cannot model intraday execution or determine which intraday level was touched first.

1. Supply 21 to 5,000 chronological `adjusted_closes`, `through`, `as_of`, positive `down_pct` below 100, positive `up_pct`, a session `horizon`, `trials` and integer `seed`. Restrict the horizon to available returns and at most 252 sessions. At most 10,000 trials are supported.
2. Normalize each rolling window to one. Count the first daily close that reaches a lower or upper threshold, otherwise count neither. All historical windows overlap, so avoid treating them as independent evidence.
3. Draw historical one-session return factors with replacement for each replay. Use the same first-close rule. Show the seed, history length, horizon and both denominators. Missing categories have zero observations.
4. Explain that resampling breaks serial dependence. Mention changes in volatility, gaps and missing costs. Never represent these frequencies as a forecast or a validated trading edge.

**Example.** The supplied 21 prices create 16 overlapping five-session windows. Report those separately from the 1,000 synthetic paths.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py timemachine --demo
```

For supplied data, use the **timemachine** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
