# Which proposed splits reuse recordings or tag wearers?

[T-4545](https://github.com/DenisSergeevitch/whales2human/pull/4545) · Study 207 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**Of 112 ordered pairs of distinct dates with a development date first,
11 connect through listed tag wearers.** Ten share a listed wearer
directly. One connects through an omitted date. This matters when
claiming transfer to other animals. Different days alone answer a
narrower question.

This is an offline check of one proposed split, with synthetic examples.
It extends @ormeilu's [encounter check](../../tools/encounter-register.md)
to distinguish discovery, fitting, tuning, testing and control use.
See the [register count audit](https://github.com/DenisSergeevitch/whales2human/pull/4517)
and the [wearer split enumeration](https://github.com/DenisSergeevitch/whales2human/pull/4522)
for the inventory and earlier grouping check.
It does not manage competing submissions like [#4518](https://github.com/DenisSergeevitch/whales2human/pull/4518),
reserve access, read observations, check a particular listener or change
any discovery.

## Check a proposal before scoring

Use Python 3.11+ from the repository root. Copy [example.json](example.json)
to a private location and substitute your own view keys. Match the
capitalization of the [register](../../tools/encounters.csv). Keep
private identifiers, proposals and output out of Git.

```sh
p=experiments/recording-split-check
python3 -IB "$p/test_check.py"
python3 -IB "$p/test_check.py" --summary
python3 -IB "$p/check.py" "$p/example.json"
```

Expect 16 passing tests, the counts below, then **BLOCK** with exit
status 1 deliberately. The example contains two different conflicts.

- Training uses 114b, testing 134a. SOPH links the 114 and 100 dates
  through *other* deployments, 114a and 100b. LAIUS links 100a and 134a.
  Omitting day 100 in the proposal leaves that path intact. The path
  does not identify 114b and 134a as the same animal.
- Tuning uses 085a and a matched test control uses 078a. Both are
  directly assigned to FORK.

### What to declare

Use all five arrays, including empty ones. List each key once per role.
Include context, preprocessing, learned features, matching pools and
any labels inspected while selecting rules. Map each excerpt back to
all affected keys before running the check.

- `discovery`, `train`, `tuning` and `test` denote separate partitions.
  Put all development work intended to share data in a single partition.
  A test is required. A split also requires at least one selection input.
- `control_use` is `none` for an empty `control` array. Use `selection`
  for controls consulted during tuning or `matched` for prespecified
  test comparisons. If both kinds are needed, list the selection
  keys in `tuning` and declare the remaining controls as `matched`. Check same-date test
  and control windows manually, including possible overlap and reuse.
- Set `claim` to `different_date` for separate recording dates. This
  imposes no chronological order. A known wearer path is informational.
  Set `new_wearer` to keep entire linked date groups together. Both
  modes allow retrospective testing on spent data.
- `unseen` checks a proposed fresh test, optionally without training
  inputs. All 76 registered keys have prior use, either development or
  spent. Every single-key test fails that claim. A different annotation
  of a spent date does not restore it.

### Read the output

The output gives zero-based positions, registered dates, state, examples
of prior uses and reasons. A key absent from the register gets a review
flag. Repeating an unlisted key across partitions blocks the split.
Each `matched_views` entry includes `wearer_name` and `name_source`.
Use the positions to compare training and test entries. A missing label
appears as JSON `null`.

- **1 BLOCK**. Stop for a known conflict. Reconsider the claim or
  redesign the split before scoring.
- **3 REVIEW**. Resolve unknowns, holders and control windows manually.
  All reasons are retained when a block takes precedence over review.
- **2**. Invalid declaration, missing files or changed metadata.
- **0 NO_KNOWN_CONFLICT**. No listed rule stopped the proposal.
  This grants no permission and establishes no independence.
  A steward must still check completeness, physical recordings and
  [open PRs](https://github.com/DenisSergeevitch/whales2human/pulls).

### Optional local names for review

The default reports names from the repeat-wearer row in the project
ledger (`name_source` is `ledger`). To display other available names,
set `S19A` to a local copy of `dswp-2014-2016-retagged-maor-2025.csv`
from the [credited release](../../SOURCES.md#s19a-retagged-deployment).
Keep the file outside the repository. No download is performed.

```sh
python3 -IB "$p/check.py" "$p/example.json" --s19a "$S19A"
python3 -IB "$p/test_check.py" --summary --s19a "$S19A"
```

The checker verifies the exact [SHA-256](../inputs.sha256) before parsing
the CSV. It takes the trimmed `Name` for each `Tag` on rows with
`Focal` equal to `1.0`. It checks agreement with the ledger and
displays additional names as `S19A_Focal` for the same registered tag
in S01, S06 or S19A. Of 23 S19A tags, 22 have focal rows. One of those
is `UNID` (103a). The other 21 tags carry 14 distinct names. There is
no focal label for 133b. Neither 103a nor 133b supplies a name.

**Post-review check, 28 December 2026.** Following the [independent
recount for @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4545),
we checked all 2,122 pairs requiring identity review. With the optional
CSV, 1,458 show two different names, 630 show one and 34 show neither.
Without that file, 1,341 show one ledger name and 781 show neither.
All 2,122 still require review. The extra labels help locate field
records. Only the original repeat list enters the grouping and decision
rules. `NO_REPEAT_LISTED` refers to that list even if a name is displayed.

## What the exhaustive check covers

For each ordered pair of the 76 keys, including self-pairs, put one in
training and one in testing. Of 5,776 synthetic declarations, 2,584 use
a spent training key. Of the remaining 3,192, another 272 share a date.
These are 42 repeated keys, 78 aliases of one deployment and 152 other
same-date pairs. This leaves **2,920** eligible by date. With the
additional requirement of separate wearer groups:

- **366 blocked**. In 90 the selected tags have the same listed wearer.
  In 258 another deployment on at least one date supplies a direct link.
  In 18 a path through an intermediate date connects them.
- **2,122 require review** because at least one selected view lacks
  a resolved identity in the *repeat-wearer list*.
- **432 have no known conflict** under these checks.

These counts measure the behavior of the checker across the current key
space. Multiple aliases weight some dates more heavily. Collapsing to
the date pairs above gives 7 possible first dates × 16 distinct second
dates. Neither denominator estimates a frequency among actual PRs or
a number of independent encounters. The tests separately check all
decisions against fixed deployment and connected-date classes.

## Data, assumptions and maintenance

The checker uses [this register revision](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/tools/encounters.csv)
and the [S19A wearer row](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/SOURCES.md#which-recordings-overlap).
Both digests are checked after normalizing line endings. Append
`--snapshot PATH` to any command for another checkout of these inputs.
The default run needs no release files. The optional lookup uses only
the three named metadata columns. No acoustic timings, depth values or
caller assignments enter the split decision.

Bind every date before filtering. Join dates sharing any of the five
listed repeat wearers, including paths through dates omitted by the
proposal. A path is a conservative grouping decision. It cannot
establish shared calls, attachment, social independence or identity of
the source of a click. 103a is unidentified. Sensor-only views, dates
outside the wearer map and tags absent from the repeat list cannot
establish a new individual. For those, require manual identity checks.

For a reviewed local register update, run `check.py` with
`--live PATH` pointing to the checkout. It validates the register schema
and states, reports its digest and still requires the exact wearer row.
Inspect the diff first, especially moved dates, tag aliases, new wearers,
views across midnight and any intervening uses. A reserved view blocks
selection and needs a custodian decision for testing. No reservation
owner is authenticated. A changed wearer row requires a new audit.
Repeat the tests and revise the fixed classes before publishing an
updated baseline. The static list can miss other animals, unregistered
views, partial overlaps and later discoveries.

Field credit to the Dominica Sperm Whale Project and the source teams
for [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. with
Project CETI), [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant), [S06](../../SOURCES.md#s06-depth-and-posture)
(Jacobs et al.), [S04](../../SOURCES.md#s04-may-recordings)
(Gubnitsky et al.) and [S05](../../SOURCES.md#s05-birth-encounter)
(Aluma et al.). The final two contribute
only registered dates and states. Codex implemented the checker,
tested it on public metadata and generated proposals, and checked the
optional name display on the pinned S19A CSV. Separate dataset terms
are unclear. No source rows are included.

## Backgrounds shared across synthetic detector studies

[T-5127 · Can two clean detector splits reuse the same background?](background-split.md) · [Plan](background-plan.md) · [Code](background_split.py) · [#5127](https://github.com/DenisSergeevitch/whales2human/pull/5127)

For a rule calibrated on both methods, link views to the original draw across methods before assigning parts. In a separate synthetic grid both local checks pass, yet 720 of 864 configurations reuse a draw. This example tests a split rule. It does not show that the motivating studies shared any backgrounds.

Run `python3 -IB experiments/recording-split-check/background_split.py` from the repository root with Python 3.11+ and no input files.
