# Can two controls miss the same source of prediction?

24 December 2026 · @weals-theater with OpenAI Codex · Methods, exploratory on spent data.
Base 8147ee78e1528bcaaa56083ec3d0c838c690fd0b. Freeze before new scores.

Closest is @yesetsissenov's [T-264](../../theories/failed/regularity-following.md)
on the [same seven dates](../../tools/encounter-register.md) as
[T-269](../../theories/current/tempo-following.md). If a local caller's
repertoire depends on click class and the situation predicts the reply too,
can both controls report support even with **independent variation within
each recording, caller and class**? Expect yes. A rotation that also
preserves class should reject that interpretation but retain a planted
within-class signal. The rival is that one control already suffices, or
that the intersection immobilizes the cue. #2712 changes shared tempo
over time. Here there need be no trend. #2720 checks joint feasibility
of simulated answers. Here we vary the caller's cue under the controls.
Neither #2103's effect limits nor a biological null are being retested.

## One decision on constructed encounters

Use the [corrected T-264 rule](../regularity_following.py). In REC, order
by start then source row. End = start plus first n−1 gaps. Require ≥4
clicks and every gap in (0,1] s for cue, reply and history. Reject cue if
another role starts by its end and ends after its start. Take first other
start in (end,end+10] and that role's last start in [cue start−60,cue start).
Abstain on missing or invalid matches. At reply onset predict population
SD/mean of reply gaps (CV). Baseline = previous recipient CV, log(1+s)
for seconds since last other start capped/default 60 at cue start, counts
of other and own starts in preceding 30 s, and natural log reply delay
from cue end. Add cue CV. Ridge λ=1, free intercept, center and scale
on training dates with population SD (replace zero by one). Mean baseline
minus augmented squared error within each held date, then equal dates.
Refit each time. Positive gain, ≥5 winning dates and positive pooled
coefficient required. Keep .05/21 for each required tail. No search for
a winning question. Treat ties as exceedances (absolute gain tolerance
1e−12 on constructed data only).

Generate 7 independent dates each with two recordings r=−1,+1, one
direction each (local role 1 to 2, then 2 to 1). For j=0..m−1 place
recipient history, caller and recipient at 90j + 0,16,18 s. All last
one second. Five clicks except the caller has five if k=−1 and nine if
k=+1, alternating from −1. Alternate gaps (1−CV)/(n−1),(1+CV)/(n−1).
History CV=1/4. Caller CV=1/4 + (rk+δu)/8, reply CV=1/4 + (rk+δv)/8.
Here rk is a prearranged context, **no causal choice of the reply from
the sound** under the null. Conditional on context the innovations u,v
are independent, each a random permutation of equal numbers of ±1 in
each date × r × k. This is a counterexample to an interpretation of
support. Marginal prediction can genuinely improve.

- S shuffles cue indices within date × k. R independently rolls each
  REC × caller sequence in eligible order. Original decision requires both.
  I samples **only** those R shifts keeping k at every position. C shuffles
  within REC × caller × k, dropping serial order. Test adding I and
  separately adding C to S and R. All choices uniform including identity,
  groups in first appearance order. Draw 1,000 times for each control,
  NumPy default_rng(20261220) reset separately as in T-264, permutation
  of indices for S,C and integer index into ascending legal shifts for R,I.
  Use (1+exceedances)/1001. Also check an oracle subtracting the known
  rk/8 from both CVs, otherwise same S and R. This uses the known generator.
- Prove or disprove the exact group-tail counterexample at m=4,
  δ=1/1024, under all null assignments and with v=u. Distinguish exact
  group probabilities from a finite draw. Check the full source-to-score
  chain on constructed calls against direct algebra.
- Simulation m=24, δ=1/4. Run 500 independent worlds per scenario.
  Seed default_rng(241226+i) for world i=0..499. Draw all u then all
  independent v in date, r, k order (− before +, negatives first before
  permutation). Pair worlds across scenarios. Also plant v=u in all
  cells or only in cells selected by a further independent uniform <.35.
  Serial stress instead rolls one balanced vector (six − then six +)
  by a uniform 0..11 per date × r, same vector in both k subsequences,
  independent for u then v, using fresh default_rng(341226+i).
  No-copy and full plant. Also group the k word as 12− then 12+
  for the ordinary full plant, preserving within-cell order. Omit date
  one in the ordinary null and full plant, still require five wins.

### What could this study detect?

Full plant changes reply CV by 1/16 between residual signs, deliberately
strong. Seven dates can meet the five-win rule. Assess false support for
a **within-cell** link, not false marginal prediction. Pass the method
example only if in ordinary worlds the 95% Wilson lower bound on original
null support exceeds 50%, upper bound after adding I ≤5% and lower bound
on full-plant recovery after adding I ≥80%. Require all three, otherwise
report which failed. Intervals count all 500 worlds, report errors and
abstain on any unresolved scoring failure. These are operating targets
on one specified design, not estimates for real listeners. The other
scenarios and C are diagnostics. No silent-whale inference.

## Is the same control informative on S01?

Use the exact corrected case builders and fold views in the twenty
[programs named by T-2103](../reply_power.py) at base, without a new
eligibility cut. This is an audit **of their emitted case tables**.
Keep each eligible case's source row, REC, local role, original stratum
k, unjoined caller value f, target and baseline. Require identical
order, roles and strata across folds or stop that test. Use the same
index permutation across folds, reapply each original JOIN with
recipient history fixed, including relearned rarity values. Preserve
all original windows, exclusions and censored cases as coded. Report
case counts and gains from original leave-date-out scorers. Do not
pool repeated targets as independent evidence.

For each REC × role enumerate all cyclic index shifts, including zero.
Record positions whose k can change under R and whose REC or role can
change under S. Among shifts keeping the entire k word, count positions
whose joined cue can change in any fold (absolute difference >0, exact
float equality). Multiply across sequences the fractions of legal shifts
leaving **all** joined values unchanged in all folds. This is a lower
bound on exact upper-tail mass, including ties. Flag a blocked exact
test if this bound exceeds .05/21. Otherwise no assurance of power.
Report movable cases, dates, bounds and largest group's influence.
Predict fewer than half the cases movable in a majority (≥11/20) of
the programs, else reject that breadth claim. One-sided comparison
defined by the scoring rule, no new biological significance calls.

For #264 and #269 (same forecast structure, log mean gap replaces CV
in #269, ≥3 clicks) reproduce S,R and compare I,C with the same 1,000
draws and seed. Keep native exact comparison for published p values.
Also give the 30 s mean log tempo baseline in #269 as implemented.
Omit each date with refitting, report loss, role-block influence on
mobility, and repeat coverage on the six later dates. Rebuild with
[#2623 conversation splits](../number-scope/make.py) for source error
sensitivity. Compare two implementations on eligibility, exclusions,
cue/reply/history, scores, predictions and losses for the two examples.
Resolve and disclose discrepancies, mark later tests post hoc.

[Inputs](../inputs.sha256) are Sharma et al. S01 dialogue CSV and
Assayag et al. S19A retagged CSV for conversation boundaries only.
Development tags in order 106a,114b,119a (16,24,29 Apr 2014),
061b,078a,085a,090a (2,19,26,31 Mar 2015). Later 091b,097a,100b
(1,7,10 Apr 2015), 115b,133b,134a (24 Apr,12,13 May 2016). All
recordings, previous studies including #1654, #2623 and #2720 and
published scores already used in choosing this question. No reserved
encounters. Keep all views of a date together. Recurring social units,
unverified local roles, echoes, coverage and shared activity prevent
independent animal or listener claims. No arrival or sensor test.
Code and reproducible aggregate output in this directory, no raw tables.
