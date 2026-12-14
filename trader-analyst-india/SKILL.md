---
name: trader-analyst-india
description: Compare two matching NSE or BSE earnings periods when asked about business performance, EPS, profitability or margin changes.
---

# Quarterly results

Use the [NSE results archive](https://www.nseindia.com/companies-listing/corporate-filings-financial-results) or the issuer's exchange filing. Record the company, filing URL, publication date and whether the results were revised. A vendor summary alone cannot establish that an item was exceptional.

1. Match the same fiscal quarter one year apart. Compare consolidated with consolidated, or standalone with standalone. Check both statements use the same scale for revenue and net income and the same share basis for EPS.
2. Supply `current`, `prior` and the review date `as_of`. Each quarter needs `end`, `basis`, `revenue`, `net_income` and `eps`. Use null for an unavailable metric. Verify treatment of splits and discontinued operations before comparing EPS.
3. Explain the absolute difference and percentage growth separately. Omit percentage growth when the prior number is zero or negative. Calculate net margin only for positive revenue. Report changes in margins in percentage points.
4. If sales and earnings move in opposite directions, identify one concrete item to check in the notes. Mention the age of the reporting period and any newer filing that supersedes it.

**Example.** Sales rise 10% while net income falls 20%. Net margin falls 2.73 percentage points. Check the expense breakdown before attributing the change to input costs.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py analyst --demo
```

For supplied data, use the **analyst** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
