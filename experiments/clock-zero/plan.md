# Does an exact timing tie occur in the reply-clock inventory?

T-1268 · @Billibonk with OpenAI Codex · exploratory audit · 31 December 2026

## Question before scoring

In [#5324](https://github.com/DenisSergeevitch/whales2human/pull/5324),
a synthetic distinction depends on the probability of zero deviation
from B's prior period. The 17 completed label sequences on eight dates
in [#5131](../reply-clocks/plan.md) are known. The same S19A dates and
overlapping S01 were examined for earlier work. No new sample is claimed.
A change of sign or loss of certainty under timestamp rounding would
challenge the stability of a three-outcome score on these exact marks.
[Close starts in #4476](../../theories/current/synchronous-whale-responses.md)
concern a different quantity, the difference between two start times.
Here we compare two intervals within one local label. Never classify any
exchange as following. Do not compare deviations across labels.

## Frozen inventory

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
Paradise and Diamant (2026), retagging Dominica Sperm Whale Project
recordings at aab40e2, and [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project,
dialogues at 7228c8e. Link only. Separate reuse terms unclear. Pin SHA-256.

- S19A 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
- S01 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2
- [Deployment key](../galapagos-ocean/extensions/dominica/deployments.csv) 17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304

Keep every tag, annotation and S06 alias of each date in the same group.
Use the [register](../../tools/encounters.csv) dates 16, 24 and 29 April
2014, 2, 19, 26 and 31 March, 1, 7 and 10 April 2015, 12 and 24 April
and 12 and 13 May 2016. All previously viewed, no training or holdouts.
No splitting across midnight, alignment between tags or generalization
to independent animals. Keep the original label screen as in #5131.

- Require 3,933 S19A rows, Duration > 0.010 and at least two clicks.
  Drop empty trimmed Whale or Focal outside 0.0 and 1.0, then starts
  at or beyond these tag seconds (sw omitted). 061b 26800, 078a 35570,
  085a 34230, 090b 32455, 106a 30625, 106b 32145, 114b 23360,
  119a 33440, 119b 31590. No cutoff on the others.
- In Tag and REC order by exact TsTo in seconds then CSV line. Remove
  both marks of every adjacent start gap at most 0.010 s and break
  there. Break at gaps over 10 s or below the preceding Duration.
  Use maximal runs of four or more. Per date choose most fourth and
  later marks, lexicographically last tag on ties. Require 234 runs,
  848 such marks and 356 switches there. In each run take only the
  first ABABA with distinct trimmed labels and a single nonempty
  trimmed Bout. Require the next mark in that run to be B in that
  Bout. Keep the original run definition even at conversation borders.
  Reproduce 35 prefixes, 17 complete, 11 missing and seven other.
  A prior local Bout sensitivity retained all completion counts.

## What counts as a fragile sign?

Conditional on a complete sequence, the own-period prediction for B3 is
2 B2 − B1. At the end of A3 only B1 and B2 enter that formula. This
retrospective audit has no two-second screen, no forecast of a return
and no inference about hearing. Measure |Y| = |B3 − 2 B2 + B1|. Report
only zero, unresolved and stable counts, no signed relations or raw rows.
For a clock rounded to the nearest h seconds without other errors, each
printed start can differ from its underlying value by at most h/2. Allow
all endpoints, giving a sharp possible deviation error of 2h. Empty
support is inconclusive. The primary prediction is that all 17 have
|Y| > 2 ms at h = 1 ms, the scale of the coarser click-gap comparison in
[#1662](../table-overlap.md). One exception defeats it. Also report
h = 0.1 ms as a finer sensitivity. These are hypothetical error budgets,
not measured timestamp resolutions. Check if all three printed times
actually lie on each proposed grid relative to zero. A grid mismatch
rules out that simple printing model, while the error bound remains a
stress test. Report min |Y| and the break-even per-start error |Y|/4.
Repeat excluding 2 March 2015, and conservatively removing all 078c and
091a due to [clock gaps](../../tools/known-faults.csv). No tuning.

## Is a second export independent calibration?

Do not use start time for linking. Match raw S19A and S01 within six-character
tag prefix, equal integral nClicks at least five and all first nClicks−1
gaps present, at least 0.015 s and within 0.00101 s of their counterparts.
Use the tolerance from #1662, restrict to mutual singleton matches in
the entire original tables, and allow no tie breaking. Record unmatched
and ambiguous cases. Compare TsTo as exact decimals after subtracting
7446.3355 s from S01 sw133a only as in [#295](../../theories/failed/recipient-pace.md#may-12-clock-check).
Report exact copies before and after the correction, differences within
0.1 ms inclusive, and counts by date. As a negative control rotate linked
S01 start values forward one place in S19A time order within each tag,
breaking ties by S19A line, excluding singleton tags from both sides of
that comparison. Report the same-start count against rotation. For the
17 triplets require all three links. Compare residuals exactly without
re-screening in S01. Coverage failure prevents any full-table claim.
Shared marks, uncorrected joins and omissions can mimic or obscure
agreement. Identical tabulated times do not calibrate actual picking
error. No independent calibration is established by either outcome.

Keep all views for this export check only. Multiple views never increase
the number of encounters. Report linkage by tag, never use identities or
wall time. Shared clicks, missing surface calls, extra gaps, echoes and
local number reuse may change the annotations. Use original unmodified
files for the arithmetic. No waveforms, movement outcomes, missing-call
inference or biological significance test. Stop on any discrepancy
between a decimal run reconstruction and a second fraction-based count.
From the root run python3 -IB experiments/clock-zero/audit.py S19A.csv S01.csv
and python3 -IB experiments/clock-zero/check.py S19A.csv S01.csv with
external input paths. Use Python 3.12 standard library only.
