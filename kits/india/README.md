# Indian equity skills

Eleven research and paper-trading workflows for NSE and BSE cash equities. Each top-level `trader-*-india/SKILL.md` contains a self-contained procedure. This directory adds a shared, offline Python runner, fictional inputs, tests, and a Gemini request builder. It uses Python 3.11+ with the standard library and an installed time zone database.

## Choose a skill

| Name | What it checks | Input |
| --- | --- | --- |
| [analyst](../../trader-analyst-india/SKILL.md) | Quarterly revenue, earnings, EPS and change in net margin | Same reporting basis one year apart |
| [news](../../trader-news-india/SKILL.md) | Headline dates, duplicates and keywords | Public titles, timestamps and source links |
| [disclosures](../../trader-disclosures-india/SKILL.md) | Filing identity and reporting delay | Public exchange disclosure rows |
| [scanner](../../trader-scanner-india/SKILL.md) | Closing range, SMA and RSI | Completed adjusted daily closes |
| [entry](../../trader-entry-india/SKILL.md) | First confirmed close beyond a fixed level or opening range | Five-minute bars and explicit session times |
| [exit](../../trader-exit-india/SKILL.md) | Hypothetical volatility bounds | Daily ranges and scenario multiples |
| [alerts](../../trader-alerts-india/SKILL.md) | One-time checks on a quote or timestamp | Rules, price, observation time and previous state |
| [budget](../../trader-budget-india/SKILL.md) | Cash, position, cost and risk ceilings | Assumed INR limits |
| [risk](../../trader-risk-india/SKILL.md) | Failed constraints for a specific quantity | Paper scenario and usage |
| [broker](../../trader-broker-india/SKILL.md) | Local ledger arithmetic, duplicate fills and overselling | Fictional paper fill and prior ledger |
| [timemachine](../../trader-timemachine-india/SKILL.md) | Time Machine price bands, threshold counts and historical checks | Adjusted closes, optional reference close, horizon and seed |

## Run a check

From the repository root, try a fictional example or pass one object on standard input.

```sh
python3 kits/india/run.py scanner --demo
python3 kits/india/run.py risk --demo
python3 kits/india/run.py scanner < /path/to/one-listing.json
python3 -m unittest discover -s kits/india
```

Use the corresponding object inside [examples.json](examples.json) as the input shape. The symbols, prices, transactions and filing rows are fictional. The exchange archive link is a source example. Keep real input files outside this checkout.

- Identify each listing as `NSE:SYMBOL` or `BSE:CODE`. Use INR, whole shares, ISO calendar dates and explicit UTC offsets for timestamps. The runner converts event times to Asia/Kolkata.
- Supply ordered, completed bars. For daily checks, `through` means the last completed session and `as_of` means the observation date. A gap greater than seven calendar days fails the freshness check. Verify missing sessions, trading holidays and corporate actions separately.
- The caller supplies data and stores any returned alert IDs, disclosure IDs or paper ledger. Nothing runs in the background. No component fetches prices, submits orders, reads brokerage credentials or connects to a network.
- Use this pack for research and hypothetical calculations. Validate data against primary records before drawing conclusions. Examples and limits are illustrative.

## Gemini

All eleven skills can supply instructions. With [Gemini CLI](https://geminicli.com/docs/cli/tutorials/skills-getting-started/), link the desired skill folder from the repository root. Keep the checkout for the optional calculations.

```sh
gemini skills link ./trader-scanner-india
```

For the [Gemini API](https://ai.google.dev/api/generate-content), the following commands print a plain instruction, a system instruction object, and a complete example request body, respectively.

```sh
python3 kits/india/run.py alerts --instructions
python3 kits/india/run.py budget --instructions --gemini
python3 kits/india/run.py news --demo --gemini
```

Only `analyst`, `news`, `disclosures` and `scanner` support building a full request from input data. The builder selects public results and omits raw URLs, private state and unknown fields. Match model citations to the one-based positions in the corresponding local result. Review free-text fields such as titles and roles before sharing them. The symbol itself can disclose an interest in the company.

The runner prints JSON and never sends it. A host application can submit a reviewed request using its own server-side API key. Keep other workflows local. Anyone using a hosted assistant should avoid pasting private data or granting it access to files containing positions, limits or credentials.

## Origin

These workflows were rewritten for Indian equities from the concepts in [Jake Schincariol’s day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill). See the [upstream MIT notice](UPSTREAM-LICENSE.txt). The Indian disclosure skill replaces the US congressional tracker. Broker functionality is limited to a simulated ledger. No upstream connector, trading service or account is required.
