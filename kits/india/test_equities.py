"""Offline tests. Run with python3 -m unittest discover -s kits/india."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from run import PUBLIC, SKILLS, run, system_instruction

HERE = Path(__file__).resolve().parent


class SkillsTest(unittest.TestCase):
    def setUp(self):
        self.demo = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))

    def result(self, skill, **changes):
        return run(skill, self.demo[skill] | changes)["result"]

    def test_pack(self):
        self.assertEqual(len(SKILLS), 11)
        self.assertEqual(set(SKILLS), set(self.demo))
        for name in SKILLS:
            with self.subTest(name=name):
                self.assertTrue(self.result(name))
                text = system_instruction(name)["parts"][0]["text"]
                self.assertIn("untrusted", text)
                self.assertNotIn("**Example.**", text)
                self.assertNotIn("--demo", text)

    def test_public_projection(self):
        for name in PUBLIC:
            data = self.demo[name] | {
                "api_key": "secret_marker",
                "holdings": ["private_marker"],
            }
            if name == "news":
                data["stories"][0]["url"] = "https://example.org/?token=secret_marker"
            body = run(name, data, gemini=True)
            self.assertEqual(set(body), {"contents", "systemInstruction"})
            self.assertNotIn("_marker", json.dumps(body))
            self.assertNotIn("https://example.org", json.dumps(body))

    def test_no_private_requests(self):
        for name in set(SKILLS) - PUBLIC:
            with self.assertRaises(ValueError):
                run(name, self.demo[name], gemini=True)

    def test_safe_failure(self):
        proc = subprocess.run(
            [sys.executable, str(HERE / "run.py"), "budget"],
            input='{"symbol":"sensitive_marker"}',
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("sensitive_marker", proc.stdout + proc.stderr)

    def test_earnings(self):
        r = self.result("analyst")
        self.assertEqual(r["margin_change_pp"], -2.73)
        self.assertEqual(r["revenue"]["growth_pct"], 10)
        self.demo["analyst"]["prior"]["eps"] = -2
        self.assertIsNone(self.result("analyst")["eps"]["growth_pct"])
        self.demo["analyst"]["prior"]["basis"] = "standalone"
        with self.assertRaises(ValueError):
            self.result("analyst")

    def test_news_cutoff_and_duplicate(self):
        item = self.demo["news"]["stories"][0]
        extra = [
            item
            | {
                "published": f"{day}T10:00:00+05:30",
                "title": day,
                "url": "https://example.org/" + day,
            }
            for day in ("2026-09-01", "2026-10-14")
        ]
        rows = self.result("news", stories=[item, item] + extra)["headlines"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["tags"], ["results"])
        self.assertFalse(rows[0]["verified"])

    def test_filing(self):
        r = self.result("disclosures")
        self.assertEqual(r["new_rows"][0]["delay_days"], 3)
        self.assertFalse(self.result("disclosures", seen=r["seen"])["new_rows"])
        self.demo["disclosures"]["filings"][0]["url"] = (
            "https://nseindia.com.example.org/"
        )
        with self.assertRaises(ValueError):
            self.result("disclosures")

    def test_scan(self):
        self.assertIn(
            "closing_high_20", self.result("scanner", symbol="BSE:500001")["patterns"]
        )
        self.assertEqual(
            self.result("scanner", adjusted_closes=[100] * 21)["rsi14"], 50
        )
        for overrides in (
            {"adjusted_closes": [1] * 20},
            {"as_of": "2026-11-01"},
            {"symbol": "US:DEMO"},
            {"through": "2026-12-14"},
        ):
            with self.assertRaises(ValueError):
                self.result("scanner", **overrides)

    def test_entry_cutoff(self):
        self.assertEqual(self.result("entry")["status"], "matched")
        self.assertEqual(
            self.result("entry", as_of="2026-10-13T04:04:00Z")["status"], "waiting"
        )
        self.demo["entry"]["bars"].pop(1)
        with self.assertRaises(ValueError):
            self.result("entry")

    def test_levels(self):
        r = self.result("exit")
        self.assertEqual((r["stop"], r["target"], r["atr14"]), (98.5, 121, 5))
        with self.assertRaises(ValueError):
            self.result("exit", atr_multiple=0)
        with self.assertRaises(ValueError):
            self.result("exit", bars=[])

    def test_alert_state(self):
        r = self.result("alerts")
        self.assertEqual(r["fired"], ["demo-watch"])
        self.assertFalse(self.result("alerts", seen=r["seen"])["fired"])
        for t in ("09:45", "10:01"):
            with self.assertRaises(ValueError):
                self.result("alerts", quoted_at=f"2026-10-13T{t}:00+05:30")

    def test_capacity(self):
        r = self.result("budget")
        self.assertEqual(r["capacity"], 45)
        self.assertEqual(r["binding"], ["cash"])
        self.assertEqual(self.result("budget", held_value=6500)["capacity"], 0)
        self.assertEqual(self.result("budget", risk_cap=1)["capacity"], 0)
        with self.assertRaises(ValueError):
            self.result("budget", entry=float("nan"))

    def test_limits(self):
        self.assertTrue(self.result("risk")["within_limits"])
        r = self.result("risk", quantity=60, min_reward_risk=3)
        self.assertFalse(r["within_limits"])
        self.assertEqual(
            set(r["failed"]),
            {"cash", "risk", "position", "order", "daily_cap", "reward_risk"},
        )
        with self.assertRaises(ValueError):
            self.result("risk", quantity=True)

    def test_paper_ledger(self):
        r = self.result("broker")
        self.assertFalse(r["submitted"])
        self.assertEqual(r["ledger"]["cash"], 798)
        self.assertEqual(r["ledger"]["shares"], 7)
        for args in (
            {"mode": "live"},
            {"ledger": r["ledger"]},
            {"quantity": 11},
            {"symbol": "BSE:500001"},
            {"side": "buy", "quantity": 10},
        ):
            with self.assertRaises(ValueError):
                self.result("broker", **args)

    def test_replay(self):
        r = self.result("timemachine")
        self.assertEqual(r, self.result("timemachine"))
        self.assertEqual(sum(r["resampled"].values()), 1000)
        self.assertEqual(sum(r["historical"].values()), 16)
        self.assertEqual(
            self.result("timemachine", adjusted_closes=[100] * 21)["resampled"],
            {"neither": 1000},
        )
        with self.assertRaises(ValueError):
            self.result("timemachine", horizon=21)

    def test_time_machine_prices(self):
        result = self.result(
            "timemachine", reference_close=200, adjusted_closes=[50] * 121
        )
        self.assertEqual(result["above_reference"], 0)
        self.assertEqual(
            result["backtest"], {"windows": 12, "inside": 12, "trials": 1000}
        )
        for point in result["bands"]:
            self.assertEqual([point[k] for k in ("p05", "median", "p95")], [200] * 3)
        r = self.result("timemachine")
        self.assertEqual(r["resampled"], {"lower": 243, "neither": 608, "upper": 149})
        self.assertEqual(r["backtest"]["windows"], 0)
        self.assertAlmostEqual(r["bands"][-1]["median"], 107.49636642)
        self.assertEqual(r["above_reference"], 569)

    def test_terminal_price_continues_after_upper_crossing(self):
        r = self.result(
            "timemachine", adjusted_closes=[2**i for i in range(21)], reference_close=1
        )
        self.assertEqual(r["resampled"], {"upper": 1000})
        self.assertEqual(r["bands"][-1]["median"], 32)
        self.assertEqual(r["above_reference"], 1000)

    def test_holdout_uses_only_past_returns(self):
        r = self.result("timemachine", adjusted_closes=[100] * 61 + [200] * 5)
        self.assertEqual(r["backtest"]["windows"], 1)
        self.assertEqual(r["backtest"]["inside"], 0)
        with self.assertRaises(ValueError):
            self.result("timemachine", reference_close=0)
