# Can two hydrophone groups match trains they formed separately?

25 December 2026 · @Serouce with OpenAI Codex. Exploratory audit,
planned before comparing click times across sites or scoring matches.

[T-2686](../../discoveries/who-clicks.md) used these same 38 nights
and checked pulse spacing at distant sensors using cuts linked to
the reference train. Replacing those cuts with a **separate train
formed at the other group** tests whether the match survives without
that help. [#2933](https://github.com/DenisSergeevitch/whales2human/pull/2933)
removed the right answer. Here it stays in the list. The change is
how we obtain the query. [T-834](../../theories/current/path-profile.md)
compared single clicks across receivers.

## Prediction and rival

In a minute with two readable references at A, use a train formed
at B to choose one of them. Also run B to A. The same group never
supplies a reference and a query reading in one trial. A third
hydrophone C supplies **time stamps only** to link the trains. Will
the spacing of pulses inside a click give at least **75% correct**
including unreadable queries and beat both median gap and level?
The rival is that coverage, view and grouping matter enough to
prevent usable matches even where two clear references are supplied.

Three correct names per four attempts is the recovery floor used
in [T-2686's later comparison](../who-clicks/plan.md). Its same-train
test set 80% among readable cases. Here we demand three in four after
counting abstentions. One decision per directed link, once the minute
is complete and the offline summaries are available. Receiver time,
no forecast of the animal's next action or assumption of hearing.
The two directions of one link are dependent.

## Data and what is already known

Use only @gulldan's [T-2686 tables](../who-clicks/README.md) from
[Rychen et al., S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
ETH Zurich v1.0, CC BY 4.0. SHA-256 of the compressed files:

- `voices.csv.gz` `eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1`
- `decisive-A.csv.gz` `bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1`
- `decisive-B.csv.gz` `821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33`
- `delays.csv.gz` `c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5`

These are the already used 20:00–04:00 UTC windows, grouped by evening,
21 November–15 December 2023 and 29 December 2023–10 January 2024.
Hold all views and both sides of midnight together. No development
nights, unused audio, training, independent replication or progress
claim. Animals could recur. Assume overlap with [T-2110](../../theories/current/s09-wideband-hear.md),
[#2882](https://github.com/DenisSergeevitch/whales2human/pull/2882)
and [#2877](https://github.com/DenisSergeevitch/whales2human/pull/2877).

Known before this audit: the parent scores (851/922 distant including C
and 2,078/2,473 later), its split-track concern, three busy nights and
the previous audit's cases, local click overlaps and misses. A structure
inventory found 160 minutes with two or more non-echo rows at **each**
site carrying C times. Only 63 had two locally clear such rows per
site. No comparison of the two sites' C lists or new correctness
scores yet. The decisive exports are selected for the parent's tests,
partly on readability. This cannot measure coverage on all raw audio.

## Exact rules

1. One train per physical voices row, header line 1. Take printed
   decimals as exact. Match delays by line and verify time, site,
   way. Match decisive times by these same three fields. Require
   unique voices keys and at most one list per key and sensor. Use
   distinct printed C times (tenths of a millisecond, offsets from
   the same minute start) as a set. No shift, rounding tolerance
   or trimming at boundaries. Compare only equal UTC minute centres.
   Omit `share` ≥0.300 as possible echoes, then rows without C.
2. For **all** remaining A/B pairs in a minute count shared C times,
   before consulting any spacing, gap, direction or level. Require
   ≥8 exact coincidences and at least half of **each** set shared.
   Reject the link if either endpoint shares ≥3 times with any
   other retained opposite-site row in that minute. Eight requires
   repeated agreement from lists typically containing at least 12
   clicks. The half rule limits partial tracks. The rival guard
   disallows another row sharing even three events.
3. For each link try both orientations. Call its reference row I
   (site S), the opposite row Q (site D). A reading at X is clear
   if `qualityX` ≥2 and `voiceX` >5.750 ms. Require I clear at S.
   Consider every other retained row J in I's site and minute, clear
   at S. Require the smaller circular difference in `way` ≥3°,
   spacing difference ≥0.100 ms using S and at most two C times in
   common with I. Use the smallest angle to I then lowest J line.
   The reference spacing and angle rules follow T-2686 question 1.
   Consult neither Q's spacing nor its quality to select an attempt.
4. Give the matcher only three numbers. Compare Q's `voiceD` with
   I and J's `voiceS`. Correct only if strictly closer to I by
   absolute difference. An unreadable query abstains, a tie misses.
   Compare `gap` (seconds) and `level` (dB) on exactly Q, I and J
   with the same strict rule, missing values count as failures.
   Also use **I's** `voiceD` instead of Q's, requiring clarity at D,
   to reproduce the parent's query construction on this subset.
   No pooled readings. Report both-clear outcomes, gains, losses,
   one-sided abstentions and neither readable. The two queries
   can share actual detections. This is a comparison of constructions.
5. Association control: in each minute with both sites, sort the
   union of all retained C times. For every nonzero cyclic shift
   of the ranks, replace rank r for **all B sets together** with
   (r + shift) modulo union size. Recount steps 2 and 3. The
   number of allowed rivals at a site stays fixed. Sum the
   within-minute means of directed attempts across minutes (zero if
   fewer than two distinct instants). This preserves time pool size,
   set sizes and within-site sharing. It is a diagnostic, not a
   physical delay or a probability of identity.

## Decision and checks

Require ≥30 distinct undirected links contributing attempts on ≥3
nights and strictly more than twice the control expectation of directed
attempts. Otherwise unresolved. Require ≥75% correct with Q and
strictly more correct than each of gap and level on the pooled
attempts and after omitting each night. Any failure retires the
prediction on this sample. No independent-click intervals.

Report exclusions, one row per case with input lines and decisions,
both orientations separately, rates with nights equally weighted,
one-night deletions, and removal of 25 November, 6 and 8 December
together. Also show each of the following sensitivities separately:

- Only the A-reference orientation when both qualified, keeping
  singletons either way. Also count every eligible J with repeats.
- Only links supported at **both** A1 and B1 by ≥8 shared printed
  instants and ≥50% of each sensor's two sets, as for C. Missing
  lists do not pass. These extra detections are used in grouping.
- Only distinct-looking I/J: ≥4 common finite delays and no three
  sensors whose I minus J delays have range ≤1.50 ms, from the
  [parent split check](../who-clicks/split.py). Also require ≥5 clicks
  of each strictly between the first and last of the other on at
  least one common local sensor among S1, S2, S3.

Timing uses the same C detector, so no inter-sensor clock correction
is applied here. Local drift, multipath, split or merged trains and
clock corrections used upstream can still affect which clicks enter
the lists. The groups' local triads form trains before distant clicks
are attached ([detector](../who-clicks/voices.py)). A link is evidence
of common detections, not a known whale or a listener. Pace may benefit
from the timing-based link. No response, new animal or encounter is
inferred from a missing list.

Run `python3 -I experiments/two-array-links/run.py --details` and
`python3 -I experiments/two-array-links/check.py`. Rebuild the links,
decisions and cyclic control independently.
