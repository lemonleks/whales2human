# T01 · Which clicks survive an independent search on each tag?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5529](https://github.com/DenisSergeevitch/whales2human/pull/5529)
[Plan before scoring](both-plan.md) · [Peaks](detections.csv) · [Matches](matches.csv) · [Numbers](both.txt) · [Replay](#replay)

**The two recorders captured common sounds. We still cannot place
those sounds on a verified movement timeline.** On 20 May 2018, two
pairs of overlapping excerpts gave 23 disjoint matches of five peaks.
Only two of the 12 earlier reference sequences survived as consecutive
peaks on both sides. A fast candidate depends on which intervening
pulses we include. Neither pair passed the timing test against the
depth records. No May observation enters the descent test.

**The repeat on the original five dates kept the same four openings.**
The one fast opening was on 19 March 2015 (078a → 078c). The three
slower ones were on 31 March (090a → 090b). Neither date supplies both
tempos for the same direction. None of the four precedes a qualifying
start. [S01](score.txt) gave 154 directed links from 462, [S19A](recovery.txt)
gave 152 from 461 and selected the same four decisions. These are two
annotations of the same observations. The [plan](plan.md) needs
within-direction comparisons on three dates and starts on two.
Both counts are zero. No Brier score or conclusion about the effect
of tempo is possible.

## Two different synchronization questions

**Sound to sound.** Using only the four waveforms, full linear
correlation put B minus A at +1.191 s for a15/b19 and −18.275 s for
a16/b21. Peak correlations were 0.485 and 0.717. These are file
offsets at a 1 ms search step. That step does not establish accuracy
at the whale or separate clock error from sound travel. Both were
within 5 ms of their prior centres.

**Sound to motion.** The same deployments appear in S429C. The table
gives time and depth at selected detections. On sw18_140a the minimum
of 73,166 depths was 206.34 m. On sw18_140b it was 91.80 m among
64,724 depths. There is no sample at 10 m or shallower and no pitch
field. The whales' time near the surface is unobserved by this list.

We scanned each recording's first half for the best constant offset
to its own list on a 5 ms grid. At that offset, the second half
needed at least ten hits and more hits than every one of 40 shifts.

- a15 and b19 yielded 2/277 and 4/494 hits. The largest shifted
  counts were 6 and 16.
- a16 and b21 yielded 0/93 and 3/96. The largest shifted counts
  were 5 and 9.

The two independently selected starts also disagreed by 10,125.121 s
and 10,118.760 s after the waveform lags and the [previously used
2093.46 s correction](../course-error/plan.md). The limit was 0.1 s.
Those discrepancies measure the failure of these placements. They
are **not estimates of clock drift**. Sparse detections, different
click types and bin edges can defeat the search.

As a post hoc check of the sign and scale, split each S429C list at
gaps over 300 s. Each had nine groups. Only A group 8 and B group 7
started within 0.1 s after that correction. In their first 90 s,
108 times on each side matched in order, all within 2 ms, with a
median A minus B of 2093.459133 s. This checks one deep sequence on
the list clocks. It supplies no start time for either audio pair.

Even a successful time match would leave the [movement requirements](plan.md#input-and-eligibility)
unmet. We need continuous pressure from 60.4 s before click one on
both tags, pitch on both near click five and 180 s of follow-up on
the possible recipient. We did not interpolate between detections,
infer pitch from audio or join May to a different deployment.

## How well did the independent detectors work?

We used the [fixed rules](https://github.com/eugeneasib/whales2human/commit/c80d28a930973503b9b2fbea0765dba83637135a)
on a previously studied day. Neither detector read a worksheet or
the other signal. Both lists and all matches were saved before
checking labels. The investigators already knew the examples.
This is a method check on reused recordings.

- [detections.csv](detections.csv) has 1,548 candidate peaks. The
  counts are 420 on a15, 735 on b19, 208 on a16 and 185 on b21.
  Each sample index starts at zero in its own 60 kHz file. A clip
  flag means the signal hit a digital rail within 2 ms.
- [matches.csv](matches.csv) records the first through fifth sample
  on each side of 51 and 4 mutually unique windows. Greedy selection
  left 20 and 3 disjoint windows. The eight shifted searches gave at
  most 1 and 0. The comparison passed in each pair. The two disjoint
  counts were 15 and 4 at energy ratio 100, 14 and 4 at 10,000,
  and 20 and 2 at 5–15 kHz. The alternative settings also beat all
  their shifts. These comparisons check synchrony, with no independent
  trials or assigned caller.
- Of the 23 retained windows, nine were fast, nine clipped on at
  least one side and two had a full 750 ms without a preceding
  detection on both sides. The flags can overlap. The earlier
  [one-way search](recovery.md) also gave 23 candidates. The two
  procedures count different units.
- Among eligible rows on each sheet, all five positions had a peak
  within 2 ms for 13/17 on a15, 12/13 on b19, 8/8 on a16 and 3/5 on
  b21. Requiring consecutive detections left 0, 1, 2 and 2 rows.
- For the **12 earlier pairs**, the comparison targets were the A
  worksheet and the [previous B estimates](peaks.csv) checked against
  the B worksheet. All five positions on both sides were found in
  12/12. Only a16 rows 19 and 21 formed matched runs under the new
  rule. Both were slow, clipped on A and lacked the preceding gap.
  Finding the component peaks was easier than grouping them.

### What changes the fast candidate?

On a16 row 7 all five target peaks occur on each tag, with **two
extra detections on each** between the first and fifth. The primary
rule fails to recover this sequence. We examined it after scoring.
The following checks are exploratory and do not replace that result.

For every start pair within 30 ms of the file lag, keep its delay
fixed. Take the next four detection pairs whose delays stay within
a specified tolerance of the first, skipping other peaks. Keep the
original gap and tempo tests. Allow overlapping windows. With tolerances
of 0.5, 1 and 2 ms the counts were 99, 130 and 167, with 7, 7 and 5
of the 12 references recovered. None of the eight shifts gave a match.
The large variation cautions against using those counts as call rates.

For row 7, tolerances of 0.5 and 1 ms recover the earlier pattern.
The five inter-tag delays span only five samples. At 2 ms another
peak pair enters in position three and moves the fifth peak on B
from sample 104088 to 100841, about 54 ms earlier. All variants
remain fast. The exact decision time is uncertain.

The two isolated primary windows are also risky. For example, at
a15 sample 7964265 and b19 sample 8035716 the first and fifth
detections match the first two clicks of one row on each sheet,
but the third matches the start of **another** row on each. Even a
preceding gap can leave an interleaved sequence. [Diagnostic code](audit.py)
and [output](audit.txt) list both examples, with one-based sheet rows.

## How much could two new annotations buy?

This post hoc check concerns the **original 11 motion records** only.
It refines the [previous 177-pair limit](extension.md). Suppose all
missing calls on both tags could be recovered. At each possible B
fifth tick keep the original pressure, speed, follow-up, pitch coverage
and fifth-tick pitch tests. Require at least one A tick with pressure
history and pitch coverage in the observed offset range widened by
1 s on each end. Ignore first-click conditions, direction consistency,
identity, actual sound and tempo. Allow offsets and A to change at every
tick. Union over A before spacing B decisions by at least 180 s.

- 423,244 possible B ticks remain. At most 342 decisions fit. Summing
  half the decision count rounded down separately on each B gives
  **at most 168 comparisons**. At most 50 spaced decisions could have
  a qualifying start. The two maxima need not be attainable together.
- Removing 19 March leaves at most **117 comparisons** and 40 spaced
  positive decisions. Widening the offset margin to 60 s adds 35
  ticks and changes neither bound. The original prediction about
  [154 ideal pairs](README.md#the-pressure-prediction-failed) still
  fails on the full sample. These ceilings assume the specified
  offsets and give no evidence that the required sounds occurred.

[ranges.py](ranges.py) produces 4,445 inclusive B intervals by ordered
tag pair at the 1 s margin, with the allowed A minus B tick offsets.
They are local 10 Hz indices. A given B tick may occur for multiple
A tags. The file omits outcomes and includes all possible times under
this relaxation. It can guide uniform retrieval if full audio becomes
available. Recheck A coverage, both first clicks, roles and verified
clocks before use. Selecting only intervals before known descents
would bias a forecast. [Counts by tag](ranges.txt).

## Sources and access

Use the [original credits and pins](README.md#records-and-credit)
and [follow-up inputs](recovery.md#inputs-and-credit). S04 by Gubnitsky,
Mevorach, Gero, Gruber and Diamant with the DSWP and Balaena teams
provides both signals and worksheets. S429C by Marques and the DTAG
field teams supplies tag, sss and z. S06 by Jacobs et al. supplies the
original motion. See [#749](../../theories/current/two-tag-labels.md),
[#1712](../../theories/current/course-error.md) and
[#5095](../../theories/current/may-next-start.md) on shared signals,
timing and May coverage. No new animal or field encounter claimed.

The availability search on 1 January 2027 found no verifiable public
bundle with both animals' waveforms, clocks, continuous depth and
pitch for this test. Specific checks follow.

- Four [DataCite queries](search.tsv) returned 71, 19, 83 and 72
  entries, 189 distinct DOIs after deduplication. We screened titles
  and followed promising records. Versions and unrelated hits remain
  in this total. The file gives the query, URL and response SHA-256
  at retrieval. Live catalogue results may change.
- [Zaffina et al. S704C](../../SOURCES.md#s704c-ceti-coverage)
  cover the relevant years. Their [release](https://github.com/nplresearch/sperm-whale-foraging-tactics#at-a-glance)
  omits raw sensors, audio and the field identifier mapping.
- [Isojunno and Miller S101B](../../SOURCES.md#s101b-buzz-tables)
  and [S243C](../../SOURCES.md#s243c-individual-buzz-clicks), with
  the 3S crews, passed all three ZIP checksums and CRC checks. The
  28 MAT files contain only clipped, ppeak, sel90 and sfromtot.
  [Wensveen et al. S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  release processed minute data. [Pérez-Jorge et al. S340A](../../SOURCES.md#s340a-azores-dive-segments)
  give dive metrics. None provided the paired waveforms.
- Mark Johnson, WHOI DTAG Project and field teams, including
  [SGULFM](../../SOURCES.md#sgulfm-gulf-of-mexico-who-the-whales-are-and-two-tag-recordings).
  Of 113 CORE outputs for [DTAG AND Physeter](https://api.core.ac.uk/v3/search/outputs?q=DTAG%20AND%20Physeter&limit=100)
  (repeat with offset 100), 14 WHOI audio entries reduce to seven
  handles. [1912/3493](https://hdl.handle.net/1912/3493) is 10 July
  2002 b. 1912/3832, 3834, 3835 are 23 August c and 3833, 3836,
  3837 are 25 August a. Only one tag per date in those entries.

Availability checks cannot exclude private releases or other
identifiers. No new access rights assumed. Only derived estimates,
code and retrieval information are included.

## Replay

Run the [original](README.md#replay) and [recipient](recovery.md#replay)
steps with the same external input directory and environments.
Use a fresh output directory. The diagnostic script reads the
checked-in primary detections and matches, so compare those first.

```sh
set -e
d=experiments/t01-onset
out=$(mktemp -d)
python3 -IB "$d/both.py" "$D" --out "$out" > "$out/both.txt"
for file in both.txt detections.csv matches.csv
do
    diff -u "$d/$file" "$out/$file"
done
python3 -IB "$d/audit.py" "$D" > "$out/audit.txt"
python3 -IB "$d/ranges.py" "$D" --ranges "$out/ranges.csv" > "$out/ranges.txt"
diff -u "$d/audit.txt" "$out/audit.txt"
diff -u "$d/ranges.txt" "$out/ranges.txt"
sha256sum "$out/ranges.csv"
```

Expected local ranges SHA-256
`461f0357c7a8ee4191c2ac752b3e826a9c0a48e7c38c789bd246b38123118173`.
The original four outputs and previous recovery outputs reproduced.
Both Python environments reproduced the new output files byte for
byte. A second implementation using explicit local maxima agreed on
all 1,548 detections and all 55 rows of matches including the flags.
Convolution on occupied bins reproduced the four clock searches.
A separate interval projection with reverse spacing reproduced the
motion bounds. These are computational checks on the same data.
