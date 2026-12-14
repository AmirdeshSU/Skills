---
name: trader-risk-india
description: Check a proposed long-side paper quantity against explicit position, cash, risk and reward constraints in INR.
---

# Paper risk limits

Keep all calculations on the device. Never infer limits, access an account or turn a result into permission to trade. For an existing holding, distinguish total exposure from the hypothetical additional position.

1. Use the budget fields `entry`, `stop`, `target`, `cash`, `reserve`, `position_cap`, `held_value`, `order_cap` and `risk_cap`. Add whole `quantity`, `risk_used`, `daily_cap` and `min_reward_risk`.
2. Validate the downside and upside bounds. Compare quantity with each capacity independently, including existing exposure and reserved cash. Sum prior planned daily risk with quantity times the entry-to-stop gap.
3. Divide upside distance by downside distance and compare with the required minimum. Report every failing limit and identify stale or unverified inputs. Refresh the calculation after any change to the scenario.
4. Explain that a passing result only covers the supplied constraints. Do not assess live order eligibility, guarantee a loss cap, or block someone from exiting a holding.

**Example.** A ₹6 gap across 45 shares implies ₹270 at the lower bound. With ₹100 of previous risk this exceeds a ₹350 daily cap by ₹20.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py risk --demo
```

For supplied data, use the **risk** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
