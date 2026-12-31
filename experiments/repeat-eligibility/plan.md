# Does the repeat buzz predict the return when the same minutes still qualify?

29 December 2026 · T-368 · @ivan-magda with OpenAI Codex · exploratory forecast audit

**Closest result.** [#3383](../../theories/failed/buzz-run-placement.md)
kept 91.5% of the repaired [T-368](../../theories/failed/buzz-direction.md)
gain after rotating repeats on these same four Norwegian pairs (241,
244/245, 255, 259), but if the exact repeat helps beyond a spell of
hunting, the real update should beat rotations that still admit every
forecast and rebuild the preceding buzz history.

A buzz is a burst of fast clicks during a possible prey chase. Does a
repeat on A improve the forecast that B starts one in the next minute
after three minutes without a marked start? A start today becomes
history in the next forecast. Moving it can create or erase opportunities.
The [earlier calculation](../buzz-run-placement/plan.md) explicitly
froze the rows and predictors. Keeping the same earlier A flags in
every row would pin all but the last flag of each consecutive run.
Keeping the run total pins that last flag too. We instead hold the
opportunities fixed and let the histories change. [#4261](../../theories/failed/paired-buzz-clustering.md#which-rotated-histories-are-possible)
checked a different constraint on stroke forecasts. [#4473](https://github.com/DenisSergeevitch/whales2human/pull/4473)
tests an interaction with inactivity.

I read the [guide](../../theories/current/listener-summary.md), ledgers,
prior plans, original and repaired outcomes (including 60/392 starts,
38 after repeats, and the influential 259 run), open PRs and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new scores seen. S148M training download unavailable here. To test
portability **within 2019**, hold out each pair in turn, refit on
the other three, pooling minutes. This deliberately changes training.
Compare controls under exactly those same fits. Do not estimate a new
percentage for the original 2005/2017 fit.

## Inputs and split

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

For each control compare G = loss(C) − loss(F) with the mean of its
own C minus F. Positive D = G − mean moved gain favors the observed
timing. Count changed strings, rejected offsets, returns whose cue can
change and repeat/return coincidences. Show counterexamples, all losses
by command and whether the sign survives omitting each pair from the
average (keep fits fixed). These are retrospective controls, with no
assumption that the offsets are exchangeable in nature.

Require reproduction of 392/60 decisions/starts and 113 runs (52 mixed)
on corrected clocks. Unresolved if they disagree, a fold cannot fit,
a pair lacks either cue or any return, or no return can change cue
anywhere. **Prediction** on corrected marks requires F to beat H and C
overall, G ≥1% of C loss as in T-368, D positive on at least three pairs
and on every deletion mean. Otherwise retire this prediction only.
Treat differences within 1e−10 nats as ties. Report the same comparison
after shifting right-tag clocks ±15 s (whole grids, no rebinning, refit
all folds, corrected flags). Check unchanged features after inserting
a start exactly at t and changing later flags, and changing A flags
after j. Independently rebuild keys and a decisive score.

This can resolve a finite forecast and a limitation of a timing control.
Four reused pairs cannot even attain a one-sided .05 sign test (best
1/16, or 1/8 without one). No absence or power claim about listener
responses. Shared dive phase, prey and detection remain rivals. A next
test needs new close pairs with verified sound arrivals and pursuit
onsets, matched on prey and prior movement.

## Replay contract

Checked the [fault list](../../tools/known-faults.md). S160W's baseline
mask retains later hours after sonar exposure. Keep that published
mask to audit the same decisions. No claim of unexposed animals. No
heading, blackfish flags or S2648R session labels enter. Use exact
elapsed lags between grids, never rounded minute identifiers.

Run `python3 -I experiments/repeat-eligibility/score.py FILE` where FILE
is the verified S160W archive. Add `--details` for row names and
individual outcomes and scores. Report original, repaired, excluded
and both shifted panels in full. Omit unsupported estimates.
