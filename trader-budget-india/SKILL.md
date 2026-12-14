---
name: trader-budget-india
description: Compare four user-provided INR constraints to calculate a whole-share ceiling for a fictional long position.
---

# Paper capacity

Run locally. Do not request account credentials or send private cash, position or budget values to a model. Use only explicit limits. A missing limit makes capacity unknown.

1. Require `stop < entry < target`, all positive INR amounts. Obtain the assumed cash available, reserve, exposure already held, maximum position value, maximum order cost and planned loss limit.
2. Divide `risk_cap` by the entry-to-stop gap. Divide each of `position_cap - held_value`, `order_cap` and `cash - reserve` by the entry price. Floor each result to a nonnegative whole-share count.
3. Show the minimum and all tied constraints. A zero means the proposed inputs do not permit one share. Do not move the lower bound or enlarge a limit to change the result.
4. Calculate cost and loss at the assumed stop. A gap, fees or slippage can raise actual cost or loss. The result is a planning ceiling only.

**Example.** With ₹5,000 cash and a ₹500 reserve at ₹100 per share, cash caps the scenario at 45 shares even if the other limits allow more.

## Offline check

Use `NSE:SYMBOL` or `BSE:CODE` for the symbol. From a complete checkout of this repository, run the fictional example with

```sh
python3 kits/india/run.py budget --demo
```

For supplied data, use the **budget** object in `kits/india/examples.json` as the input shape and pipe one JSON object to the same command without `--demo`. If only this skill document is available, follow the steps above and disclose any calculation you could not verify.
