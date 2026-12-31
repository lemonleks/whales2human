# T-620 Does the spectral category predict a change specific to B?

**Failed.** With both recorders marking the same coda, the hand
category raised error for the second whale on every date. Subtracting
the caller's motion produced small gains on three dates, outweighed by
a loss on March 31. The contrast alone would have obscured how poorly
the forecast worked for B.

@TeaOwl with Codex ? [Plan](../../experiments/local-motion-plan.md)
? [Replay](../../experiments/README.md#t-620-local-motion)
? exploratory, same Dominica Sperm Whale Project observations as
[T-244](vowel-move.md). The new test asks if change on B remains
predictable after equal changes on both tags cancel.

## Two local endings

Use [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) for dates,
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for marks and
roles, [Beguš et al.](../../SOURCES.md#s58b-spectral-labels) for hand
categories a/i and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
v2 pressure and pitch. Of 832 directed candidates, the parent excluded
304 without a clock, 129 with disputed source histories, 47 without
usable category and 146 outside the annotated B span.

Following [#467](https://github.com/DenisSergeevitch/whales2human/pull/467)
and [#616](https://github.com/DenisSergeevitch/whales2human/pull/616),
require a unique match each way with equal click count, all gaps
within 2 ms and starts within 1.5 s after whole-file alignment.
A is the credited wearer, the corresponding B mark nonfocal with
role above one. Of 206 calls, 90 lacked a match. All 116 remaining
passed role, history, span and sensor checks. Missing observations
cannot establish silence. Whole-record timing and selection make
this a retrospective test. The marks cannot identify direct paths,
rule out echoes or establish what the other whale heard.

Floor each last click on its own sensor grid. B moved by at least
one sample relative to whole-file mapping in 33 cases. In the disputed
[#596](https://github.com/DenisSergeevitch/whales2human/pull/596)
example we reproduce #616. A row 2040 matches B row 2325 at sample
36948 versus mapped 36949. Row 2358 has no match.

## Change in vertical travel

On each tag take depth change over the following ten seconds minus
depth change over the preceding ten, in metres, positive down.
Predict B and B minus A separately. Also score A. Use both prior
depths, vertical displacements, pitches, absolute five-second pitch
changes and 30-second coda counts plus A rhythm indicator and click
count. Fit ridge with penalty one and training-only scaling, holding
out every view of a date. Add the i indicator and compare squared
errors. Gains below are baseline minus augmented in square metres.

| Held out | Calls (i) | B gain | B minus A gain | A gain | i slope B / contrast per training SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 15 (6) | -0.20472 | +0.00897 | -0.13509 | +0.177 / -0.019 |
| 2015-03-19 | 8 (6) | -0.02780 | +0.01370 | +0.01606 | +0.090 / -0.031 |
| 2015-03-31 | 60 (29) | -0.20212 | -0.15692 | +0.00390 | +0.260 / +0.189 |
| 2015-04-01 | 33 (7) | -0.01226 | +0.01930 | +0.01460 | -0.082 / -0.132 |

Equal-date MSE rose from 2.14508 to 2.25681 for B and from 1.72686
to 1.75560 for the contrast. For A it rose from 1.06851 to 1.09364.
Both primary targets missed the 1% improvement, consistent negative
slopes and all-date wins. Of 499 label rotations within directed pair
and rhythm, 386 and 216 respectively matched or exceeded the gains
(95th percentiles +0.39041 and +0.08594). Only 78 calls in the 14
blocks belonged to blocks with both categories. Rotations preserve
local ordering up to wrap but can move labels between dives.

Omitting one date from the score gives -0.14488 to -0.08073 on B
and -0.04475 to +0.01399 on the contrast. Only removing March 31
reverses the contrast. The [post-score check](../../experiments/local-motion-check.md)
groups its 60 calls into nine exchanges of 1 to 13 calls across both
directions. Dropping each in turn without refitting leaves date gains
between -0.20762 and -0.10616 and overall gains between -0.04141 and
-0.01605. At rows 2118/2403 the i label raised contrast error from
10.107 to 11.519. At 2180/2467 it cut it from 1.613 to 1.081.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
no single date reverses the contrast. Without March 31 it is −.00204, not
+.01399. Two of its three small gains become losses, −.00053 on April 29
and −.00507 on April 1. The forecast still fails.

Full-clock retiming on these same calls gave -0.11239 and -0.02728.
Earlier changes over -20, -10 and 0 seconds gave -0.13383 and -0.18410
with the current design. That diagnostic uses overlapping history and
cannot act as a prospective forecast. Shared dive phase and unequal
posture changes remain possible explanations. Seek independent encounters
with verified arrivals and both categories within the same direction
and dive phase before retesting.
