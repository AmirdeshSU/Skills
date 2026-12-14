---
name: trader-disclosures-india
description: Review dated promoter or insider disclosures on NSE and BSE, distinguish ownership changes and measure reporting delays.
---

# Public transaction disclosures

Use the [NSE disclosure archive](https://www.nseindia.com/companies-listing/corporate-filings-insider-trading) or the original BSE disclosure. Work only from public records. Keep the reported role, instrument and transaction mode. This workflow replaces the US political disclosure tracker with an Indian company disclosure review.

1. Filter to the exact issuer and class of equity. Resolve the ISIN when exchange symbols differ. Keep each filing and revision identifiable. A single document can contain several transactions.
2. Supply `as_of` and `filings`. Give each row a stable `row_id` containing the exchange reference, revision and row number. Include `role`, `quantity`, `transaction`, `published`, official HTTPS `url` and `action` from acquisition, disposal, pledge, release or other.
3. Separate a pledge or release from a change of ownership. Do not label a gift, exercise or allotment an open-market trade. Preserve the original wording if the mode is ambiguous.
4. Report the calendar-day gap between the transaction and publication. Check amendments manually. Pass the returned `seen` list into the next run for this issuer to suppress repeats.

**Example.** An acquisition on 9 October published on 12 October has a three-day disclosure gap. That interval alone establishes neither a legal violation nor the person's current position.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py disclosures --demo
```

For supplied data, use the **disclosures** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
