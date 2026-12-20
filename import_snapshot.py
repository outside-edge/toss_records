"""Refresh from the last paper revision before the Shield reconciliation."""

import csv
import gzip
import io
import json
import subprocess
import sys
from pathlib import Path

REVISION = "1e3fb1d6367d99b5ff0c81ef4a964e0c575dd120"
BASE = (
    f"https://github.com/outside-edge/fairly_random/blob/{REVISION}/data/raw"
)


def read_rows(repo, filename):
    ref = f"{REVISION}:data/raw/{filename}"
    raw = subprocess.check_output(["git", "-C", repo, "show", ref])
    if filename.endswith(".gz"):
        raw = gzip.decompress(raw)
    return csv.DictReader(io.StringIO(raw.decode("utf8"), newline=""))


def main(repo):
    history = {r["id"]: r for r in read_rows(repo, "toss_evidence.csv")}
    youth = {r["id"]: r for r in read_rows(repo, "toss_candidates.csv")}
    shield = json.loads(Path("sources/sheffield_shield.json").read_text())
    wanted = set(history) | {str(row["id"]) for row in shield}
    frame = {}
    for row in read_rows(repo, "matches.csv.gz"):
        key = Path(row["url"]).stem
        if key not in wanted:
            continue
        if key in frame:
            raise ValueError(f"Duplicate scorecard {key}")
        old = history.get(key)
        if old and old["toss_up"] not in ("NA", row["team2_id"]):
            raise ValueError(f"Recheck legacy winner for {key}")
        frame[key] = {
            "id": int(key),
            "date_raw": row["date"],
            "team1": row["team1"],
            "team2": row["team2"],
            "result": row["outcome"],
            "original_winner": row["win_toss"] or None,
            "team1_id": row["team1_id"],
            "team2_id": row["team2_id"],
            "original_choice": row["bat_or_bowl"],
            "scorecard": row["url"],
            "snapshot": BASE + "/matches.csv.gz",
            "history": old,
            "history_source": BASE + "/toss_evidence.csv" if old else None,
            "youth": youth.get(key),
        }
    if set(frame) != wanted or len(history) != 1272:
        raise ValueError("Incomplete paper snapshot")
    text = "".join(json.dumps(frame[k]) + "\n" for k in sorted(frame, key=int))
    Path("sources/frame.jsonl").write_text(text)


if __name__ == "__main__":
    main(sys.argv[1])
