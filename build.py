"""Reconcile candidate tosses without changing source observations."""

import json
from collections import Counter
from pathlib import Path

CHECKED = "2026-12-20"


# Only these two fixtures have matching umpires and player scores
# documented on a second card despite a conflicting start date.
DATE_REVIEWS = {
    357349: ("ss1008", "1981-03-07", "1981-03-06"),
    357359: ("ss1018", "1981-12-17", "1981-12-18"),
}


def adjudicate(row, card):
    history = row["history"]
    if card is None:
        if row["youth"]:
            return "hold", "possible batting-first default"
        if history["toss_up"] != "NA":
            return "missing", "team-two fallback only"
        return "missing", "no winner observed"
    if not card["choice"]:
        return "hold", "single report without explicit choice"
    key = row["id"]
    fields = ("id", "team1", "team2")
    review = card.get("date_review")
    if key in DATE_REVIEWS:
        dates = card.get("ss"), row["date_raw"], card["date"]
        if (
            dates != DATE_REVIEWS[key]
            or not review
            or review["espn_date"] != row["date_raw"]
            or not review["espn_url"].startswith("https://i.imgci.com/")
            or len(set(review["umpires"])) != 2
            or not review["venue"]
            or not review["first_innings_match"]
        ):
            raise ValueError(f"{key}: invalid date review")
    elif row["date_raw"] != card["date"] or review:
        raise ValueError(f"{key}: fixture mismatch")
    if any(row[k] != card[k] for k in fields):
        raise ValueError(f"{key}: fixture mismatch")
    if (
        row["result"].split(" (with ")[0].casefold()
        != card["result"].split(" (")[0].casefold()
    ):
        raise ValueError(f"{key}: result mismatch")
    sides = {row[f"team{i}"]: row[f"team{i}_id"] for i in (1, 2)}
    if card["toss"] not in sides or card["first"] not in sides:
        raise ValueError(f"{key}: unknown side")
    decision = "bat" if card["toss"] == card["first"] else "field"
    if decision != card["choice"] or not card["url"].startswith("https://"):
        raise ValueError(f"{key}: inconsistent evidence")
    if "hold" in card:
        return "hold", card["hold"]
    winner = sides[card["toss"]]
    if row["original_winner"]:
        choice = {"bat": "1", "field": "2"}[decision]
        if (winner, choice) != (
            row["original_winner"],
            row["original_choice"],
        ):
            raise ValueError(f"{key}: control disagreement")
        return "control", "both original fields agree"
    if history["later"] not in ("NA", winner):
        raise ValueError(f"{key}: later winner disagrees")
    if row["original_choice"] in ("1", "2"):
        # This is only a consistency check on the old parser's default.
        # The card itself must explicitly report the winner and decision.
        first = row["team2" if row["original_choice"] == "1" else "team1"]
        if card["first"] != first:
            raise ValueError(f"{key}: recheck original innings order")
    if review:
        return "restore", "umpires and batting line agree, dates disputed"
    return "restore", "explicit toss and choice, fixture and innings agree"


def build():
    follow_up = {}
    for name in ("shield_leads", "lords_leads", "held_checks"):
        for lead in json.loads(Path(f"sources/{name}.json").read_text()):
            if lead["id"] in follow_up:
                raise ValueError("Duplicate follow-up")
            follow_up[lead["id"]] = lead
    checks = {}
    path = Path("sources/cross_checks.json")
    for check in json.loads(path.read_text()):
        if check["id"] in checks:
            raise ValueError("Duplicate cross-check")
        checks[check["id"]] = check
    cards = {}
    for name in ("sheffield_shield", "other"):
        for card in json.loads(Path(f"sources/{name}.json").read_text()):
            if card["id"] in cards:
                raise ValueError("Duplicate evidence")
            cards[card["id"]] = card
    records = []
    seen = set()
    for line in Path("sources/frame.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = row["id"]
        if key in seen or Path(row["scorecard"]).stem != str(key):
            raise ValueError(f"{key}: invalid key")
        seen.add(key)
        card = cards.pop(key, None)
        status, reason = adjudicate(row, card)
        lead = follow_up.pop(key, None)
        if lead:
            if status not in {"hold", "missing"} or not lead["url"].startswith(
                "https://"
            ):
                raise ValueError(f"{key}: invalid follow-up")
            if lead.get("status") == "conflict":
                status, reason = "hold", "conflicting toss winners"
        publish = status in {"restore", "control"}
        source = card or row["youth"]
        check = checks.pop(key, None)
        if check:
            teams = [row["team1"], row["team2"]]
            if key in (540764, 543979):
                teams = [name.removesuffix(" XI") for name in teams]
            if (
                check["date"] != row["date_raw"]
                or check["teams"] != teams
                or check["status"] not in ("unknown", "unavailable")
                or check.get("winner")
                or check.get("choice")
                or not check["url"].startswith("https://")
                or (
                    check["status"] == "unknown"
                    and check["result"] != row["result"].split(" (")[0]
                )
            ):
                raise ValueError(f"{key}: inconsistent cross-check")
        records.append(
            {
                "id": key,
                "team1": row["team1"],
                "team2": row["team2"],
                "date_raw": row["date_raw"],
                "status": status,
                "reason": reason,
                "winner": card["toss"] if publish else None,
                "choice": card["choice"] if publish else None,
                "checked_utc": CHECKED,
                "source": (
                    source["url" if card else "source"]
                    if source
                    else row["history_source"]
                ),
                "evidence": source,
                **({"cross_check": check} if check else {}),
                **({"follow_up": lead} if lead else {}),
                "original": row,
            }
        )
    # The tournament also includes 17 already observed fixtures.
    if len(checks) != 17 or not set(checks) <= set(range(329617, 329667)):
        raise ValueError("Unexpected unmatched cross-check")
    if follow_up:
        raise ValueError("Unmatched follow-up")
    if cards:
        raise ValueError("Unmatched evidence")
    return records


def render(records):
    return "".join(json.dumps(record) + "\n" for record in records)


if __name__ == "__main__":
    records = build()
    Path("data/records.jsonl").write_text(render(records))
    print(Counter(row["status"] for row in records))
