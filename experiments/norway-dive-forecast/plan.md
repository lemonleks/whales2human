# Can a marked coda improve a forecast from near the surface?

T-4475 · @Billibonk with OpenAI Codex · 30 December 2026 · exploratory audit.
First study commit, after metadata and published results, before extracting
new outcomes. Keep this revision. No discovery, translation or listener claim.

## Prior evidence and question

The [dive guide](../../theories/current/dive-intention.md) asks what the
sound adds to earlier motion. [#4430](../../theories/current/norway-coda-dives.md)
by @sergekzhr and [#4475](../../theories/failed/before-dive.md) by
@weals-theater found little general gain. I know @stanislavliepa's
[open #5141](https://github.com/DenisSergeevitch/whales2human/pull/5141)
and its [plan and scores](https://github.com/stanislavliepa/whales2human/blob/0fc5cc5bb6491459a563ac36530351fb0332fdee/theories/current/past-cycle.md).
They reported 8.80% lower squared error on **movement** with a past-cycle
condition on 28 onsets. Their earlier-year test was inconclusive. We reuse
exactly their archive. Reproduction checks our implementation. The new
distinctions are actual deep entry from near the surface, matching movement
through issue time, and grouping records that share UTC dates even if their
deployment IDs differ. Repeated dive phases and closely related observation
conditions could account for the apparent value of a coda. A coda-specific
gain should exceed applying the same correction to comparable unmarked
moments. Predict lower error with the mark. Failure is defined below.

## Source, prior use and grouping

[OSF version 1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
of Pipeline/experiment_clean.RData, 320502077 bytes, SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`,
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0.
Norwegian 3S field and acoustic audit teams, tables by Alec Burslem,
Patrick Miller and Saana Isojunno. Use @codeproger's primitive reader
at upstream 26537f3b42a6ae776be4d55dd05fb5488e3223e5, minute table at
177151528 and sound at 527381899 (@sergekzhr). No R execution. No audio,
positions or heading. Keep rows and traces private. Exclude sw19_255d,
failed depth. Earlier work includes S160W, S148M and S429C views of
some of the same whales. Use S2648R only. No independent or reserved data.

Before scoring I looked only at raw deployment IDs and minute UTC stamps.
Original grouping by first eight characters swYY_DDD, binding simultaneous
views and whole deployments including overnight minutes. The 33 groups are

```
05_196 05_199 08_152 09_141 09_142 09_153 09_160 10_147 10_149
10_150 16_126 16_130 16_131 16_134 16_135 16_136 17_179 17_180
17_182 17_184 17_186 17_188 17_191 19_241 19_243 19_244 19_245
19_248 19_250 19_253 19_254 19_255 19_259
```

For new tests also join groups transitively whenever any minute timestamps
fall on the same UTC date, before eligibility. This joins 16_134/135/136,
19_243/244/245 and 19_253/254/255 into three blocks, leaving 27 groups.
Sharing a date need not imply simultaneous presence. Report actual time
overlap separately. Hold out each entire group, train on all others, including
later years. This is cross-validation, not forward validation or a guarantee
of new animals. Also try retaining 2019 only for evaluation, fitting every
quantity using years through 2017 with training residuals cross-fitted by
group. Count unsupported forecasts. No adjustment of the calendar split.

## Common construction

Rebuild [#4475](../before-dive/forecast-plan.md) and
[#5141](https://github.com/stanislavliepa/whales2human/blob/0fc5cc5bb6491459a563ac36530351fb0332fdee/experiments/past-cycle/plan.md)
as follows. Within each full deployment name take integer minute k by
rounding (sfromtot − first sfromtot)/60 to nearest, missing minutes blank.
Use depth_first. Count CODA labels except original clang and trumpet.
Keep uncertain labels. Use starts and ends relative to the same origin,
duration seconds (missing = 0). No tag-to-tag timing alignment.

At t = a+2 for integer a ≥ 30 require known phase at a and uninterrupted
depth from a−30 through t. Reject any mark with start < a+1 and end ≥ a−30.
Any start in [a+1,t) makes one marked trial, irrespective of how many.
Other eligible minutes are unmarked, with no inference of silence. Assume
recognition by t. Labels were assigned retrospectively and reporting latency
is unknown. Count missing follow-up before scoring. Training and scoring use
complete depth through t+18 for movement or t+15 for entry. Preserve a list of
excluded marks. Never borrow another tag's clock.

Derive phase forward. Begin outside a dive, top clock zero, return unknown.
At a depth gap reset these at current minute, advance cycle. On valid depth
first set diving if previous minute maximum ≥200 m and depth >22.5 m.
If depth ≤22.5 or previous minimum ≤22.5, set top clock now and exit dive,
advancing cycle and setting return clock now if diving. Otherwise depth ≥200
also starts a dive. Diving phases are down, up, flat by current step, age
since top. Nondiving phase requires a return, with age since return,
surface ≤22.5 m or shallow above that depth. A step is +1 for depth increase
≥13.5 m, −1 for decrease ≥13.5 m and zero otherwise. Trend = sign of sum
of last three completed steps including the current step. Ship flag = any
of the last 60 full minutes (truncate at start) with Session neither Baseline
nor Post-prefixed, UPAS outside empty or None, or SON > 0. No claim of
unexposed animals from Session alone.

At the specified matching time require same phase, trend and ship flag. Off
surface require depth within max(25 m, 15% of target depth). Dive age within
10 min. For surface or shallow age <20 require both <20 and within 1 or 5 min,
respectively. For those rest phases at age ≥20 require both ≥20. Within each
control tag cycle use closest age then earliest, except average all matches
for long rests. Use the cycle at match time. Average cycle means within
group then groups equally. Baseline needs ten cycles on ≥3 other groups.
For a training coda exclude both its group and the evaluation group from its
own baseline. Average observed minus baseline at supported training codas
within groups, then equally over groups. This single offset is estimated on
all supported training marks, independently of same-tag comparison availability.
For movements require ≥8 contributing training groups. For direct entry also
show descriptive estimates with ≥1 training group, identifying fits with <8.
Zero means abstain from a correction. Clip adjusted entry probabilities to
[0,1], never clip movement. Score identical targets across predictors.

A past comparator uses an eligible unmarked minute b on the same recorder
in another cycle with b ≤ a−54. Use the same matching and within-cycle
selection first, then retain only minutes with their own supported baseline
excluding the held-out group. Average them within cycles then cycles equally.
Apply the same offset to those minutes as a placebo. Compare the gain at
the marked target, G, with mean gain C at these controls. Do not equate
unmarked with proven absence. No correction uses a prior control's outcome.

## Decisions fixed before scoring

1. Reproduce the 33-group movement analysis. Match at a. Outcome is the
   average of twelve steps between t+6 and t+18. Baseline, offset on every
   mark and offset only with an earlier comparison (otherwise baseline).
   Require 29 marked minutes, 32853 unmarked, 28 supported on 14 days,
   15 changed, MSE .206137, .207247 and .187999 to six decimals. Resolve
   disagreements before interpretation. Repeat unchanged on 27 UTC groups.
   As a selection challenge also require past comparators themselves to have
   a supported earlier comparison on their own tag under the identical rule,
   one extra layer only. Keep the 27-group forecast set unchanged and apply
   the correction only if a comparator survives. Report G−C and coverage.
2. **Primary direct test.** At t require depth_first ≤22.5 m and surface
   phase, for marks and controls. Match at t, including motion through t.
   Score 1 if any depth_first at t+1 through t+15 inclusive reaches 200 m,
   else 0. This predicts a near-surface to deep transition on the minute
   grid. It cannot determine exact departure time. The 22.5 and 200 m
   boundaries are the existing phase limits. The 15 min horizon follows
   [T-474](../../theories/current/chorus-dive.md). Compare Brier loss of
   baseline and offset at all supported marks, also the past-only policy.
   On marks with past comparators evaluate the same correction on unmarked
   controls. Report the signed offset, events and changes by group. A crossing
   is measurable even if the whale had already begun turning down.
3. For each analysis average squared errors within target group then equally
   across groups. Gain = baseline loss minus adjusted loss. Report the
   denominator for G−C separately. Refit after deleting each whole group
   from training, control selection and scoring. Also repeat the direct test
   and 27-group movement policy with only windows ending strictly before
   the first ship flag minute of each tag (use first raw indicator above,
   including UPAS or SON even in Baseline). Refit with earlier years as
   specified above. No training on evaluation groups.
4. Require ≥8 scored and ≥8 placebo-supported groups and ≥8 contributing
   training groups per fit in the full primary test. This uses #5141's floor
   for a specificity comparison. With enough data, require positive all-mark
   gain and G−C, both positive after each whole-group deletion with valid
   forecasts and controls. A sign reversal fails stability. Otherwise call
   insufficient support inconclusive even with an attractive point estimate.
   Movement and other checks are diagnostics, never substitutes for the
   direct decision. No selection by score.

## What could this study detect?

This audits a specified predictor on spent data. There is no identified
listener, independent arrival, test of hearing, or test of an absent response.
Only a gain robust across held-out groups and larger than its placebo would
justify carrying this rule to new, synchronized and attributed encounters.
Report omission ranges as sensitivity, not confidence intervals. Check the
main results using a separate implementation and the same pinned reader.
Run from the root with Python 3.12 and NumPy, passing the external file to
`experiments/norway-dive-forecast/score.py` and `check.py`.

## Publication note added 31 December 2026 after local scoring

The text above is the first local plan from 30 December, retained verbatim.
The public draft follows the local runs. [#5141](../../theories/current/past-cycle.md)
has since merged. [#5221](../../theories/failed/cycle-residual.md) by
@weals-theater found that the error in an earlier cycle beat the coda
adjustment for movement on the same recordings. Our primary comparison
instead asks about reaching 200 m within 15 minutes from near the surface.
Whether earlier error also helps that binary forecast is a separate
question. No outcome, rule or threshold was changed in this note.
