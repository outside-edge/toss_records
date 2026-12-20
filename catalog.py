"""Render a human-readable index of accepted corrections."""

from pathlib import Path

from build import build


def catalog(rows):
    lines = [
        "# Restored tosses",
        "",
        "Compare each original record with the linked scorecard. The first",
        "batting side is checked separately from the reported toss winner.",
        "",
        "| Match | Date | Sides | Toss winner | Decision | "
        "Batted first | Source |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in sorted(rows, key=lambda r: r["date_raw"]):
        if row["status"] != "restore":
            continue
        proof = row["evidence"]
        date = row["date_raw"]
        if "date_review" in proof:
            url = proof["date_review"]["espn_url"]
            date = f"[{date}]({url}) (archive {proof['date']})"
        lines.append(
            f"| [{row['id']}]({row['original']['scorecard']}) "
            f"| {date} | {row['team1']} v {row['team2']} "
            f"| {row['winner']} | {row['choice']} | {proof['first']} "
            f"| [{proof.get('ss') or proof['label']}]({row['source']}) |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    Path("receipts.md").write_text(catalog(build()))
