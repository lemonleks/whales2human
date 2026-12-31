# Can any coherent control change the clustered-buzz forecast?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit at
`10e19719d4`. No new encounters. I have seen the published losses, the
[original plan](plan.md), selector and [support audit](https://github.com/DenisSergeevitch/whales2human/pull/4261)
including the 101 rows with variation after matching lag sum.

On the same four Norway pairs as [T-3839](../../theories/failed/paired-buzz-clustering.md)
and #4261, even **one** changed adjacency compatible across overlapping
histories would refute a completely fixed cue, but a useful control must
also retain whole dives, gaps and availability. I expect the overlap to
remove most apparent choices. The alternative is that feasible arrangements
could substantially change held-out stroke loss. This tests that uncertainty
only. No progress check, biological null or power claim on four spent dates.
See [chance](../../theories/current/chance-summary.md) and
[movement](../../theories/current/listener-summary.md).

## Replay

Use all the rules in the [parent plan](plan.md) and [score.py](score.py)
at the base above. Reuse [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
Wensveen et al. (2025), 3S-2019-OPS crews and annotators. Original terms
unclear, link only. Verify Supplementary_data.Rdata at 0a36e4c,
SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8,
and [T-3375 index](../buzz-key/reference.csv)
e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61.
As in T-3375 and T-2964, change finite zero BUZZ_pres to one for positive
add_starts_per_row in inclusive one-based mtab ranges (244a 140, 255b 117).
Repeat with original flags and with any seven-row screen touching 244a
2019-09-02 15:51–20:14 or 255b 2019-09-12 11:04–18:41 UTC excluded,
inclusive row starts. No inferred states or 255d. No other inputs.
Hold both directions and all views (including reannotations) together by
2019 date, both sw19_241a/b Aug 29–30 across midnight, 244a/245a Sep 2,
255b/c Sep 12, 259a/b Sep 16. No split by file or new test set.

At each B row start t (UTC seconds) use B starts t−360 through t−60
and six A rows ending with start s in (t−180,t−120], most recent only.
Include t and s+60 for boundary depths, each ≥100 m. Require all seven
on each side consecutive at 60 ± .001 s, no duplicate, baseline mask 1,
finite depth_first and nonnegative finite fluken, binary DW_2h, UPAS_2h,
TS and binary BUZZ_pres on the six history rows. No filling missing flags.
Retain A dose k of 2–4 positive minutes. Predict log(1+fluken) on [t,t+60).
Only for retrospective eligibility check t and s+60 counts and masks.
The audits mark wearers' own activity. Neither proximity, receipt, direct
paths, clock drift nor action onset is known. The nominal 60 s margin
cannot establish order at the other whale. Prior movement, shared prey
and sonar (the mask allows later exposure history) can explain association.

B-only uses log1p strokes last, mean and population SD over six,
current depth, changes over three and six minutes, buzz sum and last bit.
Joint adds A's analogous stroke and depth terms at s+60, A minus B depth,
k, last bit, minimum and mean positive lag (s has lag 0), t−s−60.
Full adds A's count of adjacent positive pairs across five edges,
expected to predict fewer strokes. For historical replay include the three
flags above at t−60 in all models and at s in joint and full. Refit without
all six context flags on identical rows because [T-3107](../../discoveries/double-clicks-as-blackfish.md)
found future leakage in DW_2h. Keep historical eligibility in both.
Check mutation of later measurements and target via [check.py](check.py).

Use parent ridge (train on other three dates, row weights equal,
center, divide by training population SD or 1 for constants, penalty 10,
free intercept). Average squared errors within receiver then equally by
receiver then date. Report gains against joint, slopes, wins/losses
(ties within 1e-12), date and fixed-prediction delete-one influence.
Retain the original necessary gates of ≥2% saving, beating own, improvement
and negative coefficients each on ≥3 dates, positive savings leaving each
date out, both directions, ≥30 rows and ≥10 each with and without adjacency
per date. No chance verdict from a degenerate or uncalibrated control.

## Count the alternatives before interpreting the score

1. On scored A histories enumerate all 64 binary words separately, preserving
k, latest age and summed positive lag (hence last and mean). Count rows with
another possible adjacency even if a word was never observed. Then require
the same physical minute to agree in every scored A window on that tag.
Finally require agreement also with its role as B, preserving B dose and last
bit in scored histories. Use forward/backward compatibility of overlapping
words. Count each A row once if any complete sequence changes its cue.
Ignore unscored windows and dive structure here deliberately. This gives
an **upper bound** for stricter controls. With fits frozen, bound possible
loss by taking each row's smallest and largest squared residual over its
supported cues (adjust prediction by slope times cue change). Independent
row extrema need not be jointly attainable. Compare even the optimistic
bound to joint, own and the 2% gate. Report by date, including zero support.
2. Construct a stricter negative control. A dive is a maximal run of depth
≥10 m bracketed by depth <10 m on that tag (operational surface boundary
to include shallow approaches). Require the entire run and both brackets
valid as above, consecutive and binary, both brackets unmarked, at least
one positive in the run. Freeze all else. Within each such dive consider
every integer translation of the complete first-to-last positive string
within the run, also its reversal, zero elsewhere inside. Include identity
once, deduplicate. No wrapping, splitting, movement across holes or change
to runs and internal intervals except reversing their order. Test one dive
at a time with all other dives fixed. Retain only placements keeping every
eligible decision and every baseline feature in both directions fixed,
including no entry from otherwise eligible but dose-rejected rows.
Count dives, nonidentity placements before and after conditioning, distinct
affected predictions and fixed-fit loss range including identity. No claim
of exchangeability. A constant score cannot supply a chance comparison.
3. Independently check primary overlap support with another algorithm and
the parent's independent row reconstruction and least-squares fit. Test a
small artificial sequence where a feasible change exists. Disagreement
blocks interpretation. The control is retrospective and never a predictor.
No tuning or partner claims. If the bound cannot settle this comparison,
report the remaining uncertainty and require new matched, synchronized
dives with verified arrivals and different feasible histories.

Run the parent reproduction followed by
`python experiments/paired-buzz-clustering/dive.py "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv`
in that environment. Keep raw inputs outside the tree.

## 28 December 2026, 03:08 UTC · additional exploratory check

The original analysis above was committed and scored locally before a
draft (plan d51c69987b, result 775f2d8bec). Since then @loglapa independently
reported the same 125 to zero in [#4261](https://github.com/DenisSergeevitch/whales2human/pull/4261)
and [bounded simultaneous changes](https://github.com/loglapa/whales2human/commit/15df53d1da511fe91315f0c9424076c3f8bcf652)
at 499 of 815 when only A's dose is held. Their analysis did not refit
the stroke models. Those results and our strict losses are known.

Before scoring this extension, choose their **least restrictive** timing
comparison. Does freeing both timing summaries actually make the proposed
whole-dive control informative? Keep A's dose in each scored row but free
A's last bit, latest age and mean lag. Delete exactly those three columns
from both joint models without the six context flags. Retain all other
predictors including lead seconds, the same selections, fitting, failure
gates, one-dive edits, three flag treatments and B constraints above.
A saving now could reflect recency. A lead still requires at least 2%,
beating B-only and consistency across dates as specified above. Report
separately the number of predictions changed by at least one move and
the most changed by one move, and loss extrema including identity. Zero
changes retires this family as a chance comparator even at fixed dose.
Compare the per-row optimistic bound allowing all shared histories under
both roles to the one-dive result. No new probability estimate.

Independently verify the repaired placements with direct time comparisons
and the stripped model with augmented least squares. Also reconcile the
101 observed versus 125 possible choices by date, grouping observed cues
by direction, dose, age and lag sum. No additional recordings or scoring
rules. Use the same commands as above.
