# Can an interruption remove its own cue from a rest count?

26 December 2026 · @ormeilu · exploratory audit for [movement and hunting](../../theories/current/listener-summary.md).

Closest is [T-2447](../../theories/current/silent-sleep.md) on the same eight tags and five dates below. If a call is marked while B has already held the posture for a minute, but changing only B's *later* pitch removes that mark from the rest count, selecting completed rests could hide interruptions even with perfect marking. If the mark survives equally often either way, look elsewhere for the zero.

I saw the published 31 rests, 994 shallow marks and zero inside, [T-2461 and #3024](../../theories/current/return-to-rest.md) on the gaps before rest, and [#1640](https://github.com/DenisSergeevitch/whales2human/pull/1640) on upright starts. This asks about losing an established pose, including spells that never qualify as long rests. No new scores seen. Checked open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No fresh synchronized recording of a resting recipient identified for this test.

## Scope and clocks

Use [T-2461's files and pins](../return-to-rest-plan.md), via its inputs reader. [S06](../../SOURCES.md#s06-depth-and-posture) v2 original p and pitch, [S19A](../../SOURCES.md#s19a-retagged-deployment) tag-local marks and [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear seconds. Use published pitch even on 090b because this audits the published selection. Drift and smoothing prevent a physical onset claim. Times from zero on B's file, no offset, no inter-tag joins. Assume nominal sensor and annotation clocks only. Keep all views including S01 together per [register](../../tools/encounters.csv).

| Existing split | Dominica date and tag suffixes |
| --- | --- |
| Development | 2014-04-24 114a, 2015-03-19 078a/b, 2015-03-26 085a, 2015-03-31 090a/b |
| Spent | 2015-04-10 100a/b |

No fit, reservation or independent replication. FORK and SOPH recur. Use the same one-second samples as [rest.py](../asleep/rest.py), index nearest second times fs (10 Hz, ties even), from zero to floor(length/fs) exclusive. Use degrees. Stop on pin failure or failure to recover 31 spans, 31,028 s and zero marks by the rule below.

## What the archive can check

At each integer t, B qualifies after at least 60 consecutive seconds through t−1 with 2 < p < 40 m and pitch strictly above 50° throughout or below −50° throughout. Count age back to the start of this unbroken signed condition within [on+30, off−30). A minute is one full smoothing window of the original detector, now entirely in the past. This is a risk set for a posture change, not a sleep diagnosis.

For every S19A row on B, exclude Focal=1 or Whale=1 as possible self, then require at least three clicks and positive finite ICI1 and ICI2. Use only TsTo plus these two gaps, with t the first integer strictly after click three. Require the uninterrupted condition back through floor(TsTo)−60 and t+30 ≤ off−30. Tabulate losses in that order. No later click or final coda length is needed to time this prefix. Focal and Whale are retrospective labels. Unknown source, masking, direct path, echoes, tag slip, travel and clock error mean **abstain on every identified A→B forecast**. No sound available for independent source validation here.

Predict that after such a prefix B more often loses its pose (ten successive samples at or below 50° in the original signed direction, wholly in [t,t+30)) than at controls. Compare each eligible row to the nearest qualifying integer on that tag 60 to 1800 s away, tie earlier, same sign, age within 60 s, depth within 3 m and pitch within 10° at the preceding sample, same follow-up, no listed start of any role in the prior 60 s [u−60,u). Controls can repeat and are retrospective. Report rows by CSV line counting header, controls, misses, unmatched rows and difference in event fractions among pairs by date. A nonpositive difference fails this descriptive direction. Zero pairs is unscorable. Missing marks do not imply silence.

## Can the counting method lose an interruption?

Rebuild [T-2447](../silent-sleep/score.py). At second i require the absolute median of signed pitch over i−30 through i+29 (all 60 present) >50° and 2 < p[i] < 40. Drop runs shorter than 180 s, join survivors across gaps ≤120 s, keep half-open spans ≥300 s ending strictly before off. For each listed start of any role before off advance its floor to the first shallow (same depth limits) worn second at or after it, accepting a delay ≤2 s. Count those retained, then those inside a span.

At each qualifying t divisible by 30 (one grid point per forecast horizon, no thinning by outcome), require t+210 ≤ off−30 for a full perturbation and margin. Plant an ideal marked triplet on B at t−1, t−0.6, t−0.2. Score its start t−1, already shallow, in the unaltered detector and again from scratch after replacing **only** pitch in [t+5,t+185) by zero. This forces the predicted change for one minimum piece, long enough to break the join. A short control replaces only [t+5,t+15), the shortest scored change. Hold pressure, the mark, history, surrounding activity and all other samples fixed. Each trial starts from the original file. These are selection probes, not simulated biomechanics. Both changes leave eligibility unchanged. Count natural changes in the original windows too.

Primary score is the fraction of originally counted plants lost after sustained flattening. Report gains separately. Predict at least half lost at ages 60–179 s (before a minimum piece) and a strictly smaller fraction lost at ages ≥300 s (after the final span minimum). Report 180–299 s separately. Require both inequalities pooled and after dropping each date, else fail, undefined denominator inconclusive. Compare the brief replacement and report every date, overlaps, losses and examples. Independently reimplement the main count from the files. Replay with Python 3.12, NumPy, pandas and SciPy via `python3 -I experiments/rest-interruption/audit.py S19A.csv S06_DIR`.

## What could this study detect?

This audit resolves how often the label loses a fixed 180 s interruption against the identical unmodified windows. Half is a material loss because most early examples would then be unusable. Enumerate the finite grid exactly, with no sampling error for that grid. No power to infer absent responses is claimed. Even under ideal independent fair date signs, five wins have one-sided probability 1/32, four after deleting a date cannot reach .05 (1/16). At a .70 chance of winning a date the chance of all five is only .16807, zero chance of reaching .05 with four. Actual exposure coverage and independence are unknown. No listener check or reserved batch is at stake.

## 26 December 2026 · Follow-up after the primary score

All 931 possible other prefixes failed the history gate. A sustained change removed 192/192 early marks versus 0/553 late, a brief one removed 3 early. The gate itself spans the opening clicks. Did it miss a listener who had already turned by click three? Before checking these subcounts, split the history failure at the first click. For each of the 931 rows let k = floor(TsTo). Count rows with the full minute [k−60,k) inside buffered wear, then among them the rows with uninterrupted depth and same-sign posture in that minute using the original strict limits. Give the maximum consecutive qualifying seconds ending at k−1 for the covered rows per date. If at least one full minute qualifies, list its row and whether pose was lost before issue. This diagnostic cannot rescue the original comparison.
