"""Check the entire tournament against the pinned paper extract."""

import json
import sys
from collections import Counter
from pathlib import Path

from import_snapshot import read_rows


def main(repo):
    cards = json.loads(Path("sources/cross_checks.json").read_text())
    youth = {c["id"]: c for c in cards if 329617 <= c["id"] <= 329666}
    assert len(youth) == 50
    counts = Counter()
    for row in read_rows(repo, "matches.csv.gz"):
        key = int(Path(row["url"]).stem)
        if key not in youth:
            continue
        card = youth.pop(key)
        assert card["teams"] == [row["team1"], row["team2"]]
        assert card["date"] == row["date"]
        if card["status"] != "unavailable":
            assert card["result"] == row["outcome"].split(" (")[0]
        if card["status"] == "reported":
            side = card["teams"].index(card["winner"]) + 1
            assert row[f"team{side}_id"] == row["win_toss"]
            assert {"bat": "1", "field": "2"}[card["choice"]] == row[
                "bat_or_bowl"
            ]
        counts[bool(row["win_toss"]), card["status"]] += 1
    assert not youth
    assert counts == {
        (False, "unknown"): 30,
        (False, "unavailable"): 3,
        (True, "reported"): 13,
        (True, "unavailable"): 4,
    }
    print(counts)


if __name__ == "__main__":
    main(sys.argv[1])
