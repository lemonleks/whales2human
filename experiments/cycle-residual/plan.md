# Can earlier cycles forecast a dive as well as the coda correction?

31 December 2026 · Owner @weals-theater · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory audit.** [Our T-4475](../before-dive/forecast.md) found
that adding a correction learned at coda onsets hurt the general
forecast. On the same 28 supported Norwegian onsets,
[@stanislavliepa's #5141](../../theories/current/past-cycle.md) saved
0.018138 in day-weighted squared error by adding it only with an
earlier matched cycle. Could that cycle's own observed forecast error
do as well? The parent used its **availability** to choose when to
apply the correction. It never used the **size and sign** of that
earlier error to adjust the current prediction. A persistent error
specific to this deployment could look like information in the sound.

I expect the coda correction to beat every common fraction of the
earlier error, but not necessarily to help when added on top of it.
I read the two reports, scores including daily summaries, code and
reviews before fixing this comparison. No new scores inspected.
This tests a prediction rule on spent records. There is no claim
of an absent response or a progress check. See the
[dive guide](../../theories/current/dive-intention.md).

## Same data and comparisons

Use only [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller and Isojunno and the 3S field and acoustic audit teams,
[OSF v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1),
CC BY 4.0, 320,502,077 bytes, SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Use the [primitive reader](../tagged-course/norway/table.py), never
run R objects. No new encounters or reserved sample. Use all 33
[deployment days](../past-cycle/verify.txt) including simultaneous tags
and the 2019 records shared with S160W and S429C. Exclude sw19_255d
for failed depth. Check UPAS and SON even during Baseline per the
[fault list](../../tools/known-faults.csv). No compass or buzz fields.

Copy [the earlier-cycle plan](../past-cycle/plan.md) at
971c68309e60c84f57757a9465ce6bdea3a924f6, with the following rules.
A coda mark is assigned to a tag, and the outcome to its wearer.
There is no independent caller, recipient, propagation delay or proof
of reception. Recognition by the close of the marked minute is assumed.
Labels, sensor availability and other-day training can be retrospective.

* Sort by deployment. Group on its first eight characters. From the
  first minute's sfromtot round elapsed seconds divided by 60 to the
  nearest integer, leaving gaps blank. At reference minute a≥30
  require depth_first available a−30 through a+20 and known phase at a.
  Use CODA marks including doubtful ones except original clang and
  trumpet. Use sfromtot relative to the same origin, with missing
  duration zero. Reject any starting before a+1 and ending at or after
  a−30. A start in [a+1,a+2) makes one target regardless of multiplicity.
  Other eligible minutes are controls, with no silence assumed.
  Issue at t=a+2. Outcome y is the mean of 12 one-minute changes from
  t+6 to t+18, each +1 for ≥13.5 m down, −1 for ≥13.5 m up, else zero.
* Assign cycles forward from minute zero. Start outside a dive, top
  time zero, no return time. A depth gap clears dive and return,
  advances cycle and resets top to that minute. Previous-minute maximum
  ≥200 m and current depth >22.5 m starts a dive. Current depth or
  previous minimum ≤22.5 m resets top, ending any active dive, advancing
  cycle and marking return in that case. Otherwise depth ≥200 m also
  starts a dive. In dive match the current signed step category above,
  and age since top within 10 minutes. Outside a dive require a return.
  Match surface (depth ≤22.5 m) separately from shallow. If age since
  return is ≥20 minutes require ≥20. Else require both below 20 and age
  within one minute for surface and five for shallow.
* Match phase at a, sign of summed last three step indicators through a,
  and whether there was any ship activity in [max(0,a−60),a).
  Activity means a Session other than Baseline or Post-prefixed, or
  UPAS outside empty or None, or SON >0. Except at surface require
  depth within max(25 m, 0.15 times target depth). Take nearest age
  then earliest minute per tag cycle except for surface or shallow
  ages ≥20, where all matches in that cycle count equally.

## Learn and compare

1. Hold out the entire target day. Predict a minute from controls on
   other days, requiring at least ten cycles and three days. Average
   within cycle, then by cycle within day, then equally by day.
   Denote the forecast by b and its error y−b by r. For each training
   coda similarly exclude its own and the held-out day. Average training
   r within day, then equally across at least eight training days, to
   get the correction δ. It uses every supported training coda.
2. For each test or training coda match controls on its own tag in a
   different cycle at least 54 minutes earlier (reference to reference).
   The last possible outcome ends by a−34. After choosing minutes in
   each cycle, keep only those having supported forecasts under exactly
   the same day exclusions as the coda. Let h be the mean of those
   residuals, averaging minutes within cycle and then cycles equally.
   With no usable cycle set h=0 and apply no correction. Let c=δ on
   targets with an earlier cycle and c=0 otherwise.
3. Reproduce 29 eligible onsets, 32,853 controls, 28 supported onsets
   on 14 days, 15 with earlier support on 11 days. Check +0.018138
   overall gain and +0.028292 matched contrast to six decimals. The
   latter is the mean of 2δ(r−h) using only earlier-supported targets,
   averaging within day then equally by day. Stop on disagreement or
   input failure.
4. **Main comparison.** On all supported onsets compare squared losses,
   averaging targets within day and days equally, including unchanged
   cases. No clipping. Report b, b+c, b+λh and b+λh+c. The rival can
   choose one common fraction 0≤λ≤1 in hindsight. The best is the
   mean of rh divided by the mean of h², clipped to [0,1] (zero if
   denominator zero). Define D as this minimum rival loss minus loss
   with b+c. Positive D means c beat every fixed fraction. Report also
   the gain A from adding c to b+λh. A is linear in λ, so give both
   endpoints and any zero crossing in [0,1]. A(1) charges c² on top
   of the paired difference and keeps the full day weights.
5. Refit all stages and matches after deleting each of the 33 deployment
   days in turn, including training. As in #5141, require at least
   eight evaluation days with earlier support in every fit. Otherwise
   unresolved. If D>0 on the full roster and every omission, the
   prediction held conditionally. If D≤0 overall it failed. Otherwise
   the comparison depends on a day. Report A separately, with no vote.
   The hindsight rival is a bound, not a deployable forecast.

## Checks without a vote

* Learn λ instead from the training codas of step 1, with their own h
  from step 2. Apply the same ratio and day weights across all supported
  training codas, including h=0. Report its loss and A. For an additional
  recalibration learn the offset as the day-weighted average training
  r−λh instead of r. Again apply it only with earlier support.
  This comparison remains conditional on marked moments.
* Repeat on the earlier outcome t−18 to t−6 with all fits relearned.
  Check for gains that predate the sound. Also repeat the future
  comparison training both stages only on calendar years strictly
  before the held-out year, leaving all support requirements intact.
* Retain original day weights but hold out whole groups of consecutive
  deployment dates across tags (gap ≤1 day, transitive) together in
  training and testing, excluding the entire training target group
  when forming each training residual. This checks neighbouring days
  and possible midnight overlap, not individual independence.
  These checks use the full data without the deletion loop.
* Report unsupported counts and date contributions, recalculate the
  main comparison independently and check cases where both forecasts
  agree and where they differ. Reproduce with Python 3.12 and NumPy
  from the repository root, passing the external OSF file as DATA
  to `python3 -IB experiments/cycle-residual/score.py DATA` and
  `python3 -IB experiments/cycle-residual/verify.py DATA`.
