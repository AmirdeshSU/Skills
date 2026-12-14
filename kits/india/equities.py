"""Offline INR equity checks. Each function consumes a single JSON object."""

import re
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal
from itertools import pairwise
from math import isfinite, prod
from random import Random
from statistics import fmean
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
PAISA = Decimal("0.01")


class InputError(ValueError):
    """A safe validation message containing no input values."""


def require(condition, message):
    if not condition:
        raise InputError(message)


def number(x, *, minimum=None):
    require(type(x) in (float, int), "expected a JSON number")
    value = Decimal(str(x))
    require(value.is_finite() and abs(value) <= 10**15, "out-of-range number")
    if minimum is not None:
        require(value >= minimum, "value below minimum")
    return value


def money(x):
    value = number(x, minimum=0)
    require(
        value == value.quantize(PAISA), "INR amounts require at most two decimal places"
    )
    return value


def positive(x):
    amount = money(x)
    require(amount > 0, "expected a positive INR amount")
    return amount


def whole(x, minimum=1):
    require(type(x) is int and x >= minimum, "expected an integer within bounds")
    return x


def text(x):
    require(isinstance(x, str) and 0 < len(x.strip()) <= 500, "expected nonempty text")
    return x.strip()


def instant(value):
    stamp = datetime.fromisoformat(text(value))
    require(stamp.tzinfo is not None, "timestamp needs an explicit offset")
    return stamp.astimezone(IST)


def seen_ids(values):
    require(isinstance(values, list), "IDs must be an array of strings")
    return {text(x) for x in values}


def listing(value):
    require(
        re.fullmatch(r"(NSE|BSE):[A-Z0-9&_-]{1,30}", text(value)),
        "use NSE:SYMBOL or BSE:CODE",
    )
    return value.strip()


def series(values, minimum):
    require(
        isinstance(values, list) and minimum <= len(values) <= 5000,
        "invalid history length",
    )
    prices = [float(number(v)) for v in values]
    require(all(p >= 0.0001 for p in prices), "invalid adjusted close")
    return prices


def analyst(d):
    current, prior = d["current"], d["prior"]
    end, old = [date.fromisoformat(x["end"]) for x in (current, prior)]
    require(
        end.year == old.year + 1
        and end.month == old.month
        and (end.day == old.day or (end.month == 2 and {end.day, old.day} == {28, 29})),
        "use matching quarter ends one year apart",
    )
    require(
        current["basis"] == prior["basis"]
        and current["basis"] in ("consolidated", "standalone"),
        "mixed reporting basis",
    )
    require(end <= date.fromisoformat(d["as_of"]), "future quarter")
    result = {
        "end": end.isoformat(),
        "prior_end": old.isoformat(),
        "basis": current["basis"],
        "age_days": (date.fromisoformat(d["as_of"]) - end).days,
    }
    for key in ("revenue", "net_income", "eps"):
        a, b = current.get(key), prior.get(key)
        if a is None or b is None:
            result[key] = None
            continue
        new, base = number(a), number(b)
        result[key] = {
            "change": float(new - base),
            "growth_pct": round(float(100 * (new - base) / base), 2)
            if base > 0
            else None,
        }
    margins = []
    for q in (current, prior):
        if (
            q.get("net_income") is None
            or q.get("revenue") is None
            or number(q["revenue"]) <= 0
        ):
            margins.append(None)
        else:
            margins.append(100 * number(q["net_income"]) / number(q["revenue"]))
    result["net_margin_pct"] = (
        round(float(margins[0]), 2) if margins[0] is not None else None
    )
    result["margin_change_pp"] = (
        None if None in margins else round(float(margins[0] - margins[1]), 2)
    )
    return result


TOPICS = {
    "results": r"earnings|profits?|revenue|results?|quarterly|q[1-4]|ebitda|losses",
    "regulatory": r"sebi|rbi|cci|regulator\w*|penalt\w*|probe|show cause|fines?",
    "legal": r"court|lawsuit|insolvency|fraud|nclt|litigation|bankruptcy",
    "capital": r"dividend\w*|buybacks?|rights issue|bonus|stock split|qip|fundrais\w*",
    "management": r"ceo|cfo|director\w*|resign\w*|chairperson",
    "deals": r"merger\w*|acqui\w*|takeover|contracts?|order win|stake sale",
}


def source(value, exchange=False):
    url = urlsplit(text(value))
    require(
        url.scheme == "https"
        and url.hostname
        and not url.username
        and not url.password,
        "use a public HTTPS source",
    )
    if exchange:
        domains = ("nseindia.com", "nseindia.in", "bseindia.com")
        require(
            any(url.hostname == h or url.hostname.endswith("." + h) for h in domains),
            "expected an exchange link",
        )
    return value


def news(d):
    now = instant(d["as_of"])
    seen = set()
    rows = []
    for story in sorted(
        d["stories"], key=lambda h: instant(h["published"]), reverse=True
    ):
        when = instant(story["published"])
        if not now - timedelta(days=14) <= when <= now:
            continue
        title = text(story["title"])
        url = source(story["url"])
        key = " ".join(title.casefold().split())
        if key in seen or url in seen:
            continue
        seen.update((key, url))
        tags = [
            t
            for t, regex in TOPICS.items()
            if re.search(rf"\b(?:{regex})\b", title, re.IGNORECASE)
        ]
        rows.append(
            {
                "title": title,
                "url": url,
                "published_ist": when.isoformat(),
                "tags": tags,
                "verified": False,
            }
        )
    return {"headlines": rows}


def disclosures(d):
    now = date.fromisoformat(d["as_of"])
    seen = seen_ids(d.get("seen", []))
    rows = []
    for item in d["filings"]:
        row_id = text(item["row_id"])
        if row_id in seen:
            continue
        trade, posted = [
            date.fromisoformat(item[k]) for k in ("transaction", "published")
        ]
        require(trade <= posted <= now, "invalid disclosure dates")
        action = item["action"]
        require(
            action in ("acquisition", "disposal", "pledge", "release", "other"),
            "unknown category",
        )
        rows.append(
            {
                "row_id": row_id,
                "transaction": trade.isoformat(),
                "published": posted.isoformat(),
                "role": text(item["role"]),
                "action": action,
                "quantity": whole(item["quantity"]),
                "delay_days": (posted - trade).days,
                "url": source(item["url"], True),
            }
        )
        seen.add(row_id)
    return {
        "new_rows": sorted(rows, key=lambda x: x["published"], reverse=True),
        "seen": sorted(seen),
    }


def rsi(prices):
    changes = [b - a for a, b in pairwise(prices)]
    gain = fmean(max(x, 0) for x in changes[:14])
    loss = fmean(max(-x, 0) for x in changes[:14])
    for x in changes[14:]:
        gain = (13 * gain + max(x, 0)) / 14
        loss = (13 * loss + max(-x, 0)) / 14
    return 100 * gain / (gain + loss) if gain + loss else 50.0


def scanner(d):
    closes = series(d["adjusted_closes"], 21)
    latest, prior = closes[-1], closes[-2]
    previous = closes[-21:-1]
    average = fmean(closes[-20:])
    strength = rsi(closes)
    hits = []
    if latest > max(previous):
        hits.append("closing_high_20")
    elif latest < min(previous):
        hits.append("closing_low_20")
    if prior < fmean(previous) and latest > average:
        hits.append("reclaimed_sma20")
    elif prior > fmean(previous) and latest < average:
        hits.append("lost_sma20")
    if strength < 30:
        hits.append("rsi_below_30")
    elif strength > 70:
        hits.append("rsi_above_70")
    if rsi(closes[:-1]) < 30 and latest > prior:
        hits.append("bounce_after_low_rsi")
    return {
        "sessions": len(closes),
        "sma20": round(average, 4),
        "rsi14": round(strength, 2),
        "change_pct": round(100 * (latest / prior - 1), 2),
        "patterns": hits,
    }


def entry(d):
    start, end, now = [instant(d[k]) for k in ("opens", "cutoff", "as_of")]
    require(
        start.date() == end.date() == now.date() and start < end,
        "check IST session dates",
    )
    level = positive(d["level"]) if "level" in d else None
    minimum = whole(d.get("min_volume", 0), 0)
    if now < start:
        return {"status": "before_session"}
    expected = int((min(end, now) - start).total_seconds() // 300)
    bars = d["bars"]
    require(len(bars) >= expected, "incomplete five-minute history")
    highs = []
    first = None
    for index, bar in enumerate(bars[:expected]):
        stamp = instant(bar["end"])
        require(
            stamp == start + timedelta(minutes=5 * (index + 1)),
            "missing or misaligned bar",
        )
        high, close = positive(bar["high"]), positive(bar["close"])
        require(close <= high, "close above high")
        if "level" not in d and index < 3:
            highs.append(high)
            if index == 2:
                level = max(highs)
            continue
        if (
            first is None
            and close > level
            and (not minimum or whole(bar["volume"], 0) >= minimum)
        ):
            first = {"time_ist": stamp.isoformat(), "close": float(close)}
    return {
        "status": "expired" if now > end else "matched" if first else "waiting",
        "first_match": first,
        "level": float(level) if level else None,
    }


def exit_plan(d):
    closes = d["bars"]
    require(len(closes) >= 15, "need 15 completed daily bars")
    previous = positive(closes[-15]["close"])
    ranges = []
    for bar in closes[-14:]:
        low, close, high = [positive(bar[k]) for k in ("low", "close", "high")]
        require(low <= close <= high, "invalid daily range")
        ranges.append(max(high, previous) - min(low, previous))
        previous = close
    atr = sum(ranges) / 14
    factor = number(d["atr_multiple"], minimum=0)
    multiple = number(d["reward_multiple"], minimum=0)
    lower = (previous - atr * factor).quantize(PAISA, rounding=ROUND_FLOOR)
    gap = previous - lower
    upper = (previous + multiple * gap).quantize(PAISA, rounding=ROUND_HALF_UP)
    require(
        0 < lower < previous < upper and gap >= previous * Decimal("0.0005"),
        "invalid or too narrow a scenario",
    )
    return {
        "entry": float(previous),
        "stop": float(lower),
        "target": float(upper),
        "atr14": float(round(atr, 4)),
        "risk_per_share": float(gap),
        "paper_only": True,
    }


def alerts(d):
    now, quote = instant(d["as_of"]), instant(d["quoted_at"])
    require(
        quote.date() == now.date()
        and timedelta(0) <= now - quote < timedelta(minutes=15),
        "quote is stale or future",
    )
    price = positive(d["price"])
    seen = seen_ids(d.get("seen", []))
    ids = set()
    fired = []
    for rule in d["rules"]:
        uid = text(rule["id"])
        require(uid not in ids, "duplicate rule id")
        ids.add(uid)
        key = f"{listing(d['symbol'])}/{now.date()}/{uid}"
        kind = rule["kind"]
        if kind in ("above", "below"):
            level = positive(rule["level"])
            hit = price >= level if kind == "above" else price <= level
        elif kind == "move_pct":
            ref = positive(rule["previous_close"])
            hit = 100 * abs(price - ref) / ref >= positive(rule["percent"])
        elif kind == "time":
            when = instant(rule["at"])
            hit = when.date() == now.date() and now >= when
        else:
            raise InputError("unknown rule")
        if hit and key not in seen:
            fired.append(uid)
            seen.add(key)
    return {"fired": fired, "seen": sorted(seen), "quote_ist": quote.isoformat()}


def budget(d):
    price, stop, target = [positive(d[k]) for k in ("entry", "stop", "target")]
    require(stop < price < target, "expected stop below entry and target above")
    loss = price - stop
    limits = {
        "risk": int(money(d["risk_cap"]) / loss),
        "position": int(
            max(0, money(d["position_cap"]) - money(d["held_value"])) / price
        ),
        "order": int(money(d["order_cap"]) / price),
        "cash": int(max(0, money(d["cash"]) - money(d["reserve"])) / price),
    }
    qty = min(limits.values())
    return {
        "capacity": qty,
        "limits": limits,
        "binding": [k for k, v in limits.items() if v == qty],
        "cost": float(qty * price),
        "loss_at_stop": float(qty * loss),
        "paper_only": True,
    }


def risk(d):
    qty = whole(d["quantity"])
    price, stop, target = [positive(d[k]) for k in ("entry", "stop", "target")]
    limits = budget(d)
    gap = price - stop
    failed = [k for k, v in limits["limits"].items() if qty > v]
    if qty * gap + money(d["risk_used"]) > money(d["daily_cap"]):
        failed.append("daily_cap")
    if target - price < gap * number(d["min_reward_risk"], minimum=0):
        failed.append("reward_risk")
    return {
        "within_limits": not failed,
        "failed": failed,
        "quantity": qty,
        "loss_at_stop": float(gap * qty),
        "reward_risk": float(round((target - price) / gap, 4)),
        "paper_only": True,
    }


def broker(d):
    require(d["mode"] == "paper", "paper ledger only")
    require(
        listing(d["symbol"]) == listing(d["ledger"]["symbol"]), "wrong ledger symbol"
    )
    ledger = d["ledger"]
    held = whole(ledger["shares"], 0)
    cash = money(ledger["cash"])
    seen = seen_ids(ledger["ids"])
    uid = text(d["id"])
    require(uid not in seen, "duplicate paper fill")
    side = d["side"]
    require(side in ("buy", "sell"), "invalid side")
    qty = whole(d["quantity"])
    gross = positive(d["price"]) * qty
    delta = qty if side == "buy" else -qty
    cash += (gross if side == "sell" else -gross) - money(d["fees"])
    require(held + delta >= 0 and cash >= 0, "paper ledger cannot borrow or short")
    return {
        "mode": "paper",
        "submitted": False,
        "ledger": {
            "shares": held + delta,
            "cash": float(cash),
            "ids": sorted(seen | {uid}),
            "symbol": listing(ledger["symbol"]),
        },
    }


def timemachine(d):
    prices = series(d["adjusted_closes"], 21)
    horizon = whole(d["horizon"])
    trials = whole(d["trials"])
    seed = whole(d["seed"], 0)
    require(
        horizon <= min(len(prices) - 1, 252) and trials <= 10000,
        "insufficient history or excessive simulation size",
    )
    down, up = [float(positive(d[k])) / 100 for k in ("down_pct", "up_pct")]
    require(0 < down < 1 and up > 0, "invalid thresholds")
    ratios = [b / a for a, b in pairwise(prices)]

    def outcome(path):
        value = 1.0
        for factor in path:
            value *= factor
            if value <= 1 - down + 1e-12:
                return "lower"
            if value >= 1 + up - 1e-12:
                return "upper"
        return "neither"

    rng = Random(seed)
    history = Counter(
        outcome(ratios[i : i + horizon]) for i in range(len(ratios) - horizon + 1)
    )
    # Keep measuring the terminal close even after a threshold was crossed.
    # Sample at most 13 checkpoints so memory stays bounded at 10,000 paths.
    steps = sorted({(i * horizon + 11) // 12 for i in range(1, 13)})
    checkpoints = {step: [] for step in steps}
    draws = Counter()
    anchor = float(number(d.get("reference_close", prices[-1])))
    require(anchor > 0, "invalid reference close")
    for _ in range(trials):
        path = rng.choices(ratios, k=horizon)
        draws[outcome(path)] += 1
        price = anchor
        start = 0
        for step in steps:
            price *= prod(path[start:step])
            checkpoints[step].append(price)
            start = step
        require(isfinite(price) and price > 0, "invalid simulated price")

    def band(values):
        values.sort()

        def percentile(p):
            i, fraction = divmod((len(values) - 1) * p, 100)
            return values[i] + (values[min(i + 1, len(values) - 1)] - values[i]) * (
                fraction / 100
            )

        return {k: percentile(p) for k, p in (("p05", 5), ("median", 50), ("p95", 95))}

    bands = [{"session": 0, "p05": anchor, "median": anchor, "p95": anchor}]
    for step, values in checkpoints.items():
        bands.append({"session": step, **band(values)})

    # Up to 12 non-overlapping holdouts. At each origin, fit on prior
    # returns only. Use a separate RNG so the main replay stays reproducible.
    checks = {"windows": 0, "inside": 0, "trials": 1000}
    for end in range(len(ratios), max(0, len(ratios) - 12 * horizon), -horizon):
        start = end - horizon
        if start < 60:
            break
        train = ratios[:start]
        replay = Random(seed + start)
        sample = [
            prod(replay.choices(train, k=horizon)) for _ in range(checks["trials"])
        ]
        require(all(isfinite(v) and v > 0 for v in sample), "invalid historical replay")
        bounds = band(sample)
        actual = prices[end] / prices[start]
        checks["inside"] += int(
            bounds["p05"] - 1e-12 <= actual <= bounds["p95"] + 1e-12
        )
        checks["windows"] += 1

    return {
        "bands": bands,
        "backtest": checks,
        "history_sessions": len(prices),
        "above_reference": sum(v > anchor * (1 + 1e-12) for v in checkpoints[horizon]),
        "seed": seed,
        "horizon": horizon,
        "trials": trials,
        "historical_windows": history.total(),
        "historical": dict(history),
        "resampled": dict(draws),
    }
