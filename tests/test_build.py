import unittest
from collections import Counter
from pathlib import Path

from build import adjudicate, build, render


class TestRecords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = build()
        cls.by_id = {r["id"]: r for r in cls.rows}

    def test_release_matches_receipts(self):
        self.assertEqual(
            render(self.rows), Path("data/records.jsonl").read_text()
        )
        self.assertEqual(len(self.by_id), 1334)
        self.assertEqual(
            Counter(r["status"] for r in self.rows),
            dict(control=62, restore=96, hold=28, missing=1148),
        )
        for row in self.rows:
            self.assertTrue(row["source"].startswith("https://"))
            self.assertIn(str(row["id"]), row["original"]["scorecard"])
            if row["status"] in {"hold", "missing"}:
                self.assertIsNone(row["winner"])
                self.assertIsNone(row["choice"])

    def test_archive_checks(self):
        self.assertEqual(self.by_id[67087]["winner"], "England Women")
        self.assertEqual(self.by_id[313854]["choice"], "field")
        self.assertEqual(self.by_id[406781]["choice"], "bat")
        self.assertEqual(self.by_id[406869]["status"], "hold")
        self.assertEqual(self.by_id[67156]["status"], "hold")
        youth = [r for r in self.rows if 329617 <= r["id"] <= 329666]
        self.assertEqual(
            Counter(r["cross_check"]["status"] for r in youth),
            dict(unknown=30, unavailable=3),
        )
        self.assertFalse(any(r["winner"] for r in youth))

    def test_follow_up(self):
        leads = [r for r in self.rows if "follow_up" in r]
        self.assertEqual(len(leads), 282)
        self.assertEqual(sum(r["status"] == "hold" for r in leads), 28)
        self.assertEqual(
            self.by_id[220410]["reason"], "conflicting toss winners"
        )
        lords = [r for r in leads if "fixture" in r["follow_up"]]
        self.assertEqual(len({r["follow_up"]["url"] for r in lords}), 169)
        self.assertEqual(
            Counter(r["follow_up"]["status"] for r in lords),
            {"unknown": 22, "unavailable": 147},
        )
        for r in lords:
            lead = r["follow_up"]
            self.assertEqual(lead["date"], r["date_raw"])
            if lead["status"] == "unknown":
                self.assertEqual(r["cross_check"]["url"], lead["url"])
        shield = [r for r in leads if "espn_url" in r["follow_up"]]
        self.assertEqual(len({r["follow_up"]["espn_url"] for r in shield}), 85)
        for r in shield:
            lead = r["follow_up"]
            self.assertEqual(lead["espn_toss"], "blank")
            self.assertEqual(
                {lead["team1"], lead["team2"]}, {r["team1"], r["team2"]}
            )

    def test_shield(self):
        cards = [
            r["evidence"] for r in self.rows if "ss" in (r["evidence"] or {})
        ]
        self.assertEqual(len(set(c["ss"] for c in cards)), 140)
        self.assertEqual(len(set(c["url"] for c in cards)), 140)
        self.assertEqual(self.by_id[357251]["winner"], "Queensland")
        self.assertEqual(self.by_id[357253]["choice"], "field")
        self.assertEqual(self.by_id[67505]["winner"], "Sri Lanka Women")
        self.assertEqual(self.by_id[67452]["winner"], "West Indies Women")
        self.assertEqual(self.by_id[67452]["choice"], "bat")
        self.assertEqual(self.by_id[220410]["status"], "hold")

    def test_date_review(self):
        for key in (357349, 357359):
            row = self.by_id[key]
            self.assertEqual(row["winner"], "Queensland")
            for change in ({"date_review": None}, {"date": "1981-03-08"}):
                with self.assertRaises(ValueError):
                    adjudicate(row["original"], {**row["evidence"], **change})
        self.assertEqual(self.by_id[357391]["evidence"]["date"], "1982-12-31")
        self.assertEqual(self.by_id[357297]["choice"], "field")

    def test_bad_source_fails(self):
        row = self.by_id[357251]
        for key, value in {
            "toss": "Victoria",
            "first": "Unknown",
            "choice": "field",
            "date": "1977-11-05",
            "team1": "Tasmania",
            "result": "Match drawn",
            "url": "",
        }.items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                adjudicate(row["original"], {**row["evidence"], key: value})
