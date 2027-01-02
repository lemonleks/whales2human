# T-368 · How often does a shifted repeat forecast do as well?

31 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit

On the same four Norwegian overlaps (241, 244/245, 255 and 259),
[#5063](../../theories/current/repeat-eligibility.md) beat the mean of
eligible rotations by .003232 nats per forecast, but if repeat placement
is unusual even within a hunting spell, at most 5% of **joint draws**
from those rotations should do as well as the actual timing.

I saw the published scores, exclusions, fragile clock contrast and 24
movable returns, and checked LOG, SOURCES, known faults, the
[guide](../../theories/current/listener-summary.md), open PRs and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
[#5276](https://github.com/DenisSergeevitch/whales2human/pull/5276)
changes the buffer and search model. Here both stay as in #5063.
No new outcomes reserved. This checks how unusual the reported gain
is within its own control distribution. It cannot test absence of a
response or advance a translation stage.

## Replay rules

Copied from [the parent plan](../repeat-eligibility/plan.md) at 29747acc.
Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al.
and 3S-2019-OPS, Supplementary_data.Rdata at 0a36e4c, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
[UTC coverage](../buzz-side/README.md#views-and-screening) below is the
full minute grid, first through last bin starts, seconds omitted for
display only. Each row is one fold including both directions, overnight
data, plotted and reannotated views. No new encounters, reservations,
partial dates or claim of new animals across days.

| Fold | Left tag, UTC 2019 | Right tag, UTC 2019 |
| --- | --- | --- |
| 241 | 241a Aug 29 08:33 to 30 07:59 | 241b Aug 29 09:43 to 30 06:37 |
| 245 | 244a Sep 1 19:20 to 3 05:55 | 245a Sep 2 19:23 to 3 08:16 |
| 255 | 255b Sep 12 07:11 to 13 00:50 | 255c Sep 12 08:04 to 12 16:16 |
| 259 | 259a Sep 16 09:25 to 16 15:28 | 259b Sep 16 10:28 to 17 09:00 |

Rely on field assignments and wearer annotations independent of timing.
Exclude all other devices including [double deployments](../../SOURCES.md#s164f-double-deployments)
and 255d with pressure failure. Only [241](../../theories/failed/norway-pair-separation.md)
has strong proximity evidence. No continuous attachment check, raw
sample rate, channel delays, direct arrivals, competing peaks, clipping,
masking, echoes, range or drift bounds here. Attributed starts on the
two tags can be compared. No claim of hearing or clean source isolation.

Use [T-3375's index](../buzz-key/reference.csv), SHA-256
`e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61`,
of [T-2964's S300F repairs](../buzz-marks/README.md) checked against
S2648R. For positive add_starts_per_row turn original BUZZ_pres
zeros at first_row through last_row (1-based file positions, inclusive)
to ones, 140 on 244a and 117 on 255b. Also run unchanged and, separately,
unchanged with fitBool_baseline false across maximal runs of depth_first
not below 15 m (including missing) containing ≥5 repairs, as in
[the entry replay](../buzz-entry/score.py). No other fills.

## Decisions and fits

Copy [T-368](../buzz-direction/score.py) and [#3383](../buzz-run-placement/plan.md).
Sort by datetime per ind. Round UTC starts to 0.1 s, no offset. Require
60 s steps. A history needs five completed baseline bins (fitBool_baseline
true), finite fluken and binary starts, and six finite depth_first values
through the end boundary. At each B bin start t require this history,
depth ≥20 m at t, no marked start in the last three bins. Use the
other tag's last bin j ending ≥30 s before t (lag <90 s), requiring
history through its end and ≥1 start in j−2 or j−1. Otherwise abstain.
The cue x is a start in j. After issue require B baseline and a measured
target y in [t,t+60 s), counting losses by x. Zero permits ongoing
buzzing. Earlier responses are screened out and movement can already
be underway. The buffer is no guarantee of arrival before action.

For each tag take end depth, log(1 + max(0,end depth)), last signed and
absolute step, net and summed absolute travel, last and mean strokes in
those five bins. Own H uses B's eight values plus its oldest two flags.
Context C adds A's eight, its four flags before j, absolute end depth
difference and lag in seconds. Fit logistic y on H and C and x on C
(q), standardizing by training mean and population SD (replace SD
<1e−10 by 1). Minimize summed natural log loss plus 5 times squared
slopes, intercept unpenalized. Add log(1.5) × (x − q) to C log odds
for F, no tuning. Score mean log loss per pair, then pairs equally.

## Can the repeat move?

For each direction alone, freeze B, both movement and coverage records
and the trained models. Split scored t at gaps over 60 s. Rotate x left
within each run through every offset from zero to length minus one,
including identical strings with multiplicity. Outside those bins keep
A flags unchanged. Compare three controls.

1. Move x alone with context and q fixed as in #3383.
2. Same, but retain only offsets leaving the **entire set** of scored
   B rows unchanged on re-screening, including outside the run.
3. Primary control. Use the retained offsets, recomputing C and q from
   the moved A history for every row. Each run independently draws a
   uniform retained offset. Average exactly over the combinations
   touching j−4 through j. Two adjacent A flags can touch only one run
   since runs are separated by at least one fixed bin. Thus the
   j−2 or j−1 screen factors across runs. Check that property.
   The opposite direction is a separate diagnostic with roles swapped,
   never two simultaneous edits of one recording.

## New test

Use control 3. Independently sample one offset **per run per draw**,
shared across every affected history. Combine the two directional
diagnostics independently in each draw. These are score comparisons,
not physically simultaneous changes. Keep all training fits fixed.
Use NumPy PCG64 seed 5063 reset per version, 200,000 draws, integer
indices in ascending offset order, folds as above, left as A first,
runs chronological. Compute G = mean(context loss minus updated loss)
within pair then average pairs equally. Count draws with G at least
actual minus 1e-10. Report 95% Wilson bounds for simulation error only.
Support requires positive actual gain and upper bound ≤.05, fail if
nonpositive or lower bound >.05, otherwise unresolved. Require parent
repaired 392 decisions, 60 returns, 113 runs and actual and exact mean
gains within 1e-6 of .005158 and .001925 or stop. Show each pair,
drop each from averaging, repeat on original and excluded inputs.
No assumption that marks are naturally exchangeable.

Separately convolve the exact counts of returns after repeats across
runs, weighting offsets equally within run. Report pooled upper tail
including ties, to distinguish capturing starts from changing predicted
risks. Independently reconstruct this count by testing each shifted
string against all candidate gates and factoring the binary chance
at each return (at most one per run). Synthetic check with outcomes
01 and flags 01 vs 10 should give one vs zero hits, 11 ties.
Run python3 -I experiments/repeat-tail/score.py FILE on the
[parent environment](../repeat-eligibility/README.md). Keep the parent
--details command for every observed miss.

31 December, before scoring, explicit split clarification. As in #5063,
train on all scored minutes pooled across the other three folds for
each held-out pair. Refit separately per input version. For an independent
gain check compare with the parent exact average on all four folds.
