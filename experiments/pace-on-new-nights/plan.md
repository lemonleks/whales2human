# When the pulses are unclear, use the rhythm

25 December 2026 · @Serouce with OpenAI Codex

[The earlier test, T-2942](https://github.com/DenisSergeevitch/whales2human/pull/2942)
tried the combination **after** seeing the score. It recovered 75/80
vs 68 for pace and 55 for pulse spacing, all on three nights. On
[other dates](../who-clicks/plan.md#nights) from the same station,
will it beat each part alone? Keeping the rule fixed while rebuilding
the missing timing labels can distinguish complementarity from an
advantage restricted to those few minutes. The rule has learned no
parameters. This tests association between recordings of click trains,
with no claim about a particular whale, reception or behavior.

## Split and inputs

Use [Rychen et al., S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
ETH Zurich v1.0, CC BY 4.0. The [T-2686 tables](../who-clicks/README.md)
and detector are by @gulldan with Claude.

| Role | UTC coverage and prior use |
| --- | --- |
| Choice of rule, excluded here | [38 evenings](../who-clicks/files.sha256) from 21 Nov to 15 Dec 2023 and 29 Dec to 10 Jan 2024. All views and dates, including nights without choices, stay out. |
| Test of the combination | All [576 files](../who-clicks/development.sha256) on calendar dates 17–28 Dec 2023, 00:00–04:00 and 20:00–24:00. Group each 20:00–04:00 interval by evening UTC, including half nights on either edge. Keep all sensors, repeated directions, excerpts and analyses of a recording together. Verify date, name and digest disjointness. |

These dates developed the parent detector. They can overlap other
studies such as [T-834](../../theories/current/path-profile.md).
Individuals could recur. This is a frozen check on recordings outside
the combination study, within the same collection. It cannot settle
transfer to other populations or advance a listener claim.

[development.csv.gz](../who-clicks/development.csv.gz) SHA-256
`18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5`.
Use its printed numbers as exact, header line 1. The T-2686 list of
click times covers the other split. Recover times afresh here. Known
before scoring are the earlier results, coverage, directions and
availability of eligible reference pairs from a structural inventory.
No new cross-site timing match or decision inspected. There are 6,944
rows and **30 possible minutes in 19 files**, 17 minutes on the
evening of 19 December. This concentration could make the test small.

## Which sound to read

1. Omit possible echoes (`share` ≥0.300). A local triad always uses
   three microphones, so a row with fewer than four cannot have C,
   the middle hydrophone. Among the remaining rows require both sites
   and at least one possible pair of references in one site at the
   same UTC minute centre. Both must be locally readable, ≥3° apart
   in smaller circular bearing and ≥0.100 ms apart in local pulse
   spacing. Readable at X means `qualityX` ≥2 and `voiceX` >5.750 ms.
   This is a necessary screen only. Do not condition on the other
   site's readability, a successful link, pace or correctness.
2. From the seven-channel 200 kHz bottom FLACs take the target
   minutes plus 20 s before and 10 s after each, clipped to each
   600 s file. Merge touching or overlapping cuts. Use integer samples
   in half-open intervals. The first ten extra seconds warm up the
   filter, the adjacent blocks cover arrivals outside a minute.
   Use the original [clicks.py](../who-clicks/clicks.py) detector
   and [voices.py](../who-clicks/voices.py) grouping at revision
   [da5ea1688](https://github.com/DenisSergeevitch/whales2human/tree/da5ea16887bf82a157260ee8d5582ea6ca8b3151/experiments/who-clicks)
   with their unchanged constants. Keep the ten-second processing
   grid and the original file time origin. Use `bottom_hydrophones.yaml`
   v2.0, SHA-256
   `7bb04fd3759ca1def67baaa49d4bcc43a0a41756ec34e595145c6fff6bf43e4a`,
   evaluating each clock correction at the full file midpoint.
   Record SHA-256 on each decoded interleaved signed 16-bit little-endian
   cut. Match all rows in retained minutes by minute, site and bearing
   printed to 0.001°. Check click and channel counts and median gaps.
   Resolve input or extraction discrepancies before any score.
3. Use [decisive.py](../who-clicks/decisive.py) timing conventions.
   Store distinct arrival offsets from the start of the minute in
   tenths of ms, formatted to 0.1 ms before conversion to integers.
   Keep negative and late arrivals. A link compares readings from
   the same C clock. Attaching those readings to a train still depends
   on clock corrections, the 40 ms allowance in the detector, echoes
   and grouping. No physical identity or order between whales follows.

## Fixed decision

Follow [T-2942's association and score](https://github.com/Serouce/whales2human/blob/f819231c20314c29850d21e8c01c2a164fc8f942/experiments/two-array-links/plan.md#exact-rules)
and [fallback](https://github.com/Serouce/whales2human/blob/86e0873ae829427d28764103b7fcde8ad83c9f63/experiments/two-array-links/checks.md).
Use **every** non-echo row with C in the screened minutes, including
rows the earlier exports could miss.

1. Within each minute link A to B if their C sets share ≥8 exact
   times and at least half of each list. Reject a link if either
   endpoint shares ≥3 times with any other opposite row. Label with
   times alone. Try both directions of the link.
2. Given reference I and opposite query Q, find another row J at
   I's site meeting the reference pair rules above with I and
   sharing ≤2 C times with I. Pick smallest angle to I then lowest
   line number. No eligible pair means no choice.
3. Once the minute and its offline measurements are available,
   choose the closer reference by absolute difference of local
   pulse spacing within a click. **Only if Q is unreadable**, use
   the median gap between clicks (`gap`, seconds) on all three
   rows. A tie never triggers fallback. Compare with gap alone,
   local spacing alone and received level (`level`, dB) on the
   identical choices. Strict wins only. Missing values and ties
   count against recovery. The only inputs to each distance are
   three measurements, one per row, never a reading from C.
4. Tabulate physical I/J/Q lines, hits, errors, ties, abstentions,
   paired gains and losses, fallback-only results and exclusions.
   For a timing control cyclically shift ranks of all B times on C
   together in each minute's sorted union of C times. For each
   nonzero shift recount choices. Sum the per-minute means, zero
   with fewer than two times. This preserves set sizes and within-site
   coincidences. Timing-based inclusion may still help pace.

## Decision and uncertainty

Report the number of distinct links, minutes and nights, pooled and
equal-night recovery, and the range leaving out one contributing
night at a time. Require ≥75% recovery and strictly more wins than
**both** pace and pulse spacing alone, pooled and after each night
deletion. Report any failure of that prediction on this sample.
Keep the previous evidence floor of ≥30 distinct contributing links,
≥3 nights and more than twice the shifted expectation of choices.
Below that floor the general advantage remains unresolved even with
a perfect score. Give no interval based on independent clicks.

As checks, keep A as reference when both directions qualify, and
separately require the same ≥8 and half-of-each match at both A1
and B1. Also test the earlier export restriction. Following T-2686's
[decisive.py](../who-clicks/decisive.py), use the entire non-echo
table to mark:

- Both rows in same-site, same-minute pairs locally clear and ≥3°
  apart where at least one is clear at C or at the other group.
- Both rows in same-site pairs clear on pooled readings and ≥5°
  apart, and each pooled-clear row there 60, 120 or 180 s later
  within 2° of one and ≥3° from the other, whenever such a row exists.
  For pooled clarity use unsuffixed `voice` and `quality`.

Redo the link and rival steps retaining only marked rows with C.
These checks cannot change the decision. Recount cases with a second
implementation. Verify the old 75/80 separately before the new score.
Run `python3 -I experiments/pace-on-new-nights/run.py` from the root
with the small derived arrival table. Keep raw audio outside Git.
