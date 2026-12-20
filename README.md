# Cricket toss records

[Browse the 96 recovered tosses](receipts.md) or inspect the [complete evidence ledger](data/records.jsonl).
Each line is one JSON object keyed by the ESPN scorecard number. The data
cover the 1,272 missing tosses in an earlier Fairly Random extract plus 62 comparison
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
- [Other evidence](sources/other.json) supports 18 restorations. Two are
  women's Tests, 12 are women's ODIs, three are first-class matches and
  one is a World Twenty20 warm-up. The two 1990 Ireland cards list the
  sides in reverse order. Both orders are in the receipts. We compare
  the victory margin without requiring identical balls-remaining text.
- We hold 28 leads. For the first 1970 match at Lord's,
  [ESPN](https://i.imgci.com/db/ARCHIVE/1970S/1970/R-O-W_IN_ENG/R-O-W_ENG_17-22JUN1970.html)
  names England XI. [Wisden](https://wisdenblog.wordpress.com/2019/02/07/the-odd-couple/)
  says Gary Sobers won and sent England in. Both accounts put England
  first at bat, so innings order cannot resolve the conflict. The 23
  youth reports and two 2009 warm-ups name the first batting side as the
  toss winner on PCB cards. We require corroboration given the suspected
  default. NZC confirms the Netherlands game (406781), but marks 406869
  unknown. PCB 21770 reports a choice to field, which the batting-first
  default cannot produce. The two 1998 Denmark reports are secondary
  summaries without a verified toss on the linked cards. Another 1,148
  missing tosses still have no usable candidate.

## Search coverage

[Source checks](sources/cross_checks.json) distinguish an explicit unknown
from an inaccessible source. The [1998 youth tournament index](https://archive.nzc.nz/Events/MTN_Under-19s_World_Cup_1997-98.html)
links to NZC and CricketArchive. All 30 readable cards among the 33
missing matches say the toss was unknown. Of 17 already recorded, 13
readable cards agree on winner and choice. Seven cards were unavailable.
Run `python3 check_youth.py ../fairly_random` against the pinned snapshot.
The 17 comparison games are in this audit file only.

The [Lord's fixture index](https://cricketarchive.com/Archive/Grounds/11/596_f.html)
yielded [169 date matches](sources/lords_leads.json) for 1824–1900.
Team names sometimes differ, so these are leads. All 22 readable cards
explicitly mark the toss unknown. The other 147 were inaccessible.

The [28 follow-up checks](sources/held_checks.json) yielded no confirmation.
Of 23 youth cards, 15 have blank toss fields and eight explicitly say
unknown. Both Denmark cards are blank. The two warm-up sources give a
schedule or a result without a toss. The 1970 accounts conflict.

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

## Sheffield Shield follow-up

[All 85 leads](sources/shield_leads.json) link to both the CricketArchive
index targets and archived ESPN scorecards. We could not access the
CricketArchive cards. All ESPN cards match on teams and result, but
each has a blank toss field. For 357355 the index gives November 6, 1981,
one day earlier than ESPN. The other 84 dates agree.

## Optional exports

Run these optional tools from this directory with Python 3.11 or later,
R and jsonlite. Keep the paper in `../fairly_random`. The evidence refresh
also reads that checkout's Git history, `../toss_up` and `../get_cricket_data`.
Use an existing output directory. These commands replace files there.
For a comparison run, point `out` at an empty directory first.

```sh
out=$(mktemp -d)
Rscript --vanilla import_tosses.R "$out"
Rscript --vanilla source_evidence.R "$out"
python3 county_tosses.py /path/to/cch_json.zip "$out"
```

The first command converts [the ledger](data/records.jsonl) to
`toss_records.rds`, including each receipt. The second creates
`date_evidence.csv` and `toss_evidence.csv`. The third extracts
`county_tosses.csv` from [Cricsheet](https://cricsheet.org/downloads/cch_json.zip),
including the uncontested flag. Fairly Random builds from its own files
and does not import the ledger or any follow-up findings.

## Compare scorecards

These read-only checks run separately from the refresh and from `make check`.

- `make sources` compares scorecard exports in the sibling checkouts above,
  `../side_order` and the raw Cricsheet files in `../player_value` or `../war`.
- `make benchmark ODIS=/path/to/odis_json.zip` compares the two ESPN exports
  against [Cricsheet ODIs](https://cricsheet.org/downloads/odis_json.zip).
- After `make -C ../fairly_random analysis`, run
  `python3 validate_cricsheet.py /path/to/all_json.zip` to check the
  retained games and missing tosses against [all matches](https://cricsheet.org/downloads/all_json.zip).
