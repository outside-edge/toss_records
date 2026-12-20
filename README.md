# Cricket toss records

[Browse the 80 recovered tosses](receipts.md) or inspect the [complete evidence ledger](data/records.jsonl).
Each line is one JSON object keyed by the ESPN scorecard number. The data
cover the original 1,272 missing tosses in Fairly Random plus 62 comparison
matches whose tosses were already recorded.

## Read one record

```sh
python3 -c 'import json; print(json.dumps(next(r for r in map(json.loads, open("data/records.jsonl")) if r["id"] == 357251), indent=2))'
```

Each line includes the original fields, an immutable Git reference to the
input, the scorecard URL, review date in UTC, decision and rationale. The
`evidence` object contains the extracted facts when a candidate exists.
An unresolved row has no published winner or choice. Its source points to
the candidate or the historical comparison by ID. The timestamp describes
our review, not the date a search engine crawled a page.

## Collection and decisions

- [Shield evidence](sources/sheffield_shield.json) contains facts transcribed
  from publicly indexed CricketArchive scorecards. We searched by season,
  sides and competition, and recorded the scorecard number, series identifier,
  teams, start date, toss, decision, first batting side and result. Search
  coverage is incomplete. Direct access may require a subscription. No full
  scorecards or archived page copies are redistributed.
- We matched both sides and the result. Start dates match except for
  ss1008 and ss1018. For each, the two sources agree on the ground,
  umpires and a first-innings batting line. The receipts show both dates.
  We retain ESPN's date pending independent confirmation. The first batting side must
  agree with the explicitly stated choice. A match won by the first batting
  team cannot identify who won the toss. The original client could supply
  team two by default. We use its inferred innings order only as a check.
- In 62 controls both the toss winner and decision agreed. The 78 newly
  supported Shield matches span 1977–86 and include 58 involving Queensland.
  These are targeted cases, not a representative validation sample.
- [Other evidence](sources/other.json) includes a PCB scorecard corroborated
  by a later ESPN export. CricketArchive wt52 names West Indies Women
  as choosing to bat in Bangalore on October 31, 1976. The older ESPN
  card says the toss is unknown. Both links are in the receipt.
  We hold one 1970 lead without an explicit choice
  and 23 youth claims consistent with an automatic batting-first default.
  The remaining 1,168 lack a usable candidate. Missing evidence here does
  not establish that there was no toss.

## Rebuild

Python 3.11 or newer and its standard library suffice. Run `make check` to
verify the checked-in records, including deliberately corrupted examples.
Run `make build` to regenerate both outputs after editing evidence. The
reviewed source observations are inputs. Neither command depends on a live
website or credentials. For a new collection, record when the evidence
was actually checked and preserve the original observations.

To reproduce [the starting frame](sources/frame.jsonl), run
`python3 import_snapshot.py ../fairly_random` with the paper's Git history
available. It reads a fixed pre-recovery commit and uses URL stems to
avoid a duplicated numeric ID. Historical dates are retained verbatim as
`date_raw`. The paper handles date corrections separately.

## Outstanding Shield searches

[Unverified scorecard links](sources/shield_leads.json) pair 85 missing
fixtures with public index entries. The index date for 357355 is November
6, 1981, one day earlier than ESPN. The other 84 dates and all team pairs
agree. The scorecards were inaccessible during this review. These links
supply no assignments and the build does not read them. Check each linked
card for the fixture, explicit toss and decision before adding evidence.
