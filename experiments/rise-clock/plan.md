# Does a recent coda help predict a rise on a clock set without the calls?

1 January 2027 · @khakhulin with OpenAI Codex · main a51690aa
· exploratory · [Listener guide](../../theories/current/listener-summary.md).

On these same six Dominica dates [@TeaOwl #5417](../rise-prefix/README.md)
predicted 77.0% of 37 rise outcomes from pressure just before a listed
start, versus 62.0% always saying no. If the **occurrence** of another
whale's listed coda carries information beyond movement and shared activity,
it should help on a schedule chosen without that immediate cue, including
intervals with no such entry. I predict smaller Brier error with the recent
mark than without it or with a minute-old mark. The strongest rival is
a climb already detectable on the tag during a bout of activity. The
[caller-label test](../still-median/README.md) only compared calls. Our
[match audit](../../theories/failed/still-matches.md) depended heavily on
2 March. Neither asked this question on a regular grid.

I saw those outcomes, lines, the [earlier references](../still-reference/README.md),
and checked S06 fields, input versions and approximate **history and mark
support** by tag (~200 eligible times before all repairs, about half
marked). No new grid outcomes or fits computed. I checked the log, failures,
sources, open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
I found no fresh synchronized encounters there for this check. No waveform
analysis, independent replication, or interpretation of an absent response.

## Who and when

Use [these files](inputs.sha256) and [pinned tables and reader](repo.sha256).
[Credits and terms](../still-bouts/README.md#inputs). S19A, Dominica Sperm
Whale Project via Assayag, Gero, Paradise and Diamant, link only. S06,
Jacobs et al. v2, CC BY 4.0. Use exactly #5417's tags. Keep every view of
a date together, including any reannotation or S01 overlap. No separate
recordings added. Individuals might recur. Split by deployment year/day
from filenames, never by row date.

- 2014-04-29, 119a/b
- 2015-03-02, 061b
- 2015-03-19, 078a/b/c
- 2015-03-26, 085a
- 2015-03-31, 090a/b
- 2015-04-10, 100b

Use tag seconds as published. No wall-clock adjustment. CSV line 1 is
header. Match Tag swDDDx to swYY_DDDx. Keep nClicks ≥3, nonblank Focal
0 (putative other A) or 1 (putative wearer B), excluding every line in
[suspect rows](../s19a-rows/rows.csv). A mark becomes available at listed
TsTo + Duration in binary64. Operate on annotations as if available then.
Assignments may use later context, loudness, shared clicks or echoes.
No independently identified sender, hearing, arrival order or direct path.

Issue at every positive multiple of 10 s below original pressure length
in seconds. The cue C is any 0 end in (t−10,t]. Ten seconds matches
#5417's recent pressure history and gives each end one bin. To restrict
to recently annotated bouts require at least one mark of **either**
label in (t−310,t−10], five prior minutes excluding the cue bin.
No mark means no qualifying entry. No inference about silence. Keep even
mixed bins. One forecast per qualifying tick, no thinning.

Use native 10 Hz samples i=10t with zero origin and double precision.
Require pressure finite throughout [t−310,t], then separately (t,t+30].
Require all those samples inside the file and on_whale_s ≤ time <
off_whale_s from deployments.csv, before int(10 × END) samples where
listed in tools/s06.py. Exclude FAULTS [a,b] there from round(10a)−10
through round(10b)+10 inclusive, and 078c at or beyond 16346 s, as in
[#5159](../still-bouts/plan.md). No interpolation. Require finite tag-frame
A over the last ten seconds (i−99 to i). Require p at every whole second
from t−30 to t inclusive in [10,400] m and range ≤2 m. Count history,
band, motion, recent-annotation exclusions then lost outcomes by C.
No selection on later motion.

Use [#5417's crossing](../rise-prefix/plan.md). In samples i+1 to i+300
find the first run of ten consecutive readings all ≥2 m shallower or all
≥2 m deeper than p[i]. Predict 1 if shallower first, 0 for deeper first
or no run. Separately reproduce the 37 reissued lines, sides and pressure
rule using [their selection](../rise-prefix/addition.md). Take j=ceil(10 TsTo)−1
for eligible 0 rows, require the same pressure coverage over j−300 to j
and the same band and range at j−300,j−290,…,j. No recent-mark or A
requirement. In (j,line) order per tag take first then ≥600 ticks from
last taken, require follow-up afterwards. A missing follow-up costs a slot.

## Forecasts fixed before scoring

Compare on identical ticks. Give a constant fitted intercept, and also
report the [#5417 rule](../rise-prefix/README.md) predicting rise when
G(t) = max pressure on [t−10,t] minus p(t) ≥0.5 m. Fit these nested
logistic models with an intercept. Depth in metres, changes positive down.

- **P** pressure and phase. Depth now, changes over the last 2, 10, 30 and
  120 s (endpoint differences), sum of absolute one-second changes over
  30 s, G(t), its ≥0.5 indicator, and whether p was <10 m at any whole
  second in [t−120,t].
- **A** adds two measures of prior motion. For the last 100 tag-frame A
  vectors, RMS Euclidean distance from their mean, and Euclidean distance
  between the means of the first and last 50. Both survive a fixed rotation
  or reflection. Avoid repaired or drifting body angles. Tag slip, filtering
  and contact can still affect them.
- **B** adds log(1+count) for each label in (t−310,t−10] and any wearer
  end in (t−10,t]. This is the main comparator.
- **C** adds the current other indicator to B. **L** instead adds any other
  end in (t−70,t−60]. L controls for earlier activity and is partly redundant
  with the counts. Report also **P+C** to check what the richer controls cost.

Hold out each whole date in turn. Average ticks equally per tag, tags
equally per date, dates equally. In each training set standardize every
non-intercept feature by that weighted mean and population SD (constant
columns become zero), clip standardized values at ±4 in train and test.
Minimize 10 times the **sum of training date means** of natural logistic
loss plus half the sum of squared non-intercept coefficients. Ten is a
fixed shrinkage convention for overlapping records, not an independent
trial count. Never optimize it. If a training fold has only one class or
fewer than two dates, report unsupported. No threshold fitting.

Primary loss is date-balanced mean squared probability error on all
eligible ticks. Also report performance restricted to C-marked and
unmarked ticks with weights recomputed, dates, counts, actual rises,
misses and false alarms at probability ≥0.5. Show influential individual
wins and losses by tag and grid index. Refit after deleting each date.
Report ranges as sensitivity, not confidence intervals. No independent
trial inference on overlapping horizons.

## Challenges and decision

- Separately shift **all** end times by −1 and +1 s and redo selection and
  fitting. Compare with nominal by refitting each on the intersection of
  all three schedules, report losses and changes in C. These are stresses,
  not known clock bounds.
- Remove every S19A line or other_line listed in tools/shared-clicks.csv
  or tools/coda-pairs.csv. Repeat selection and refit, also compare on
  common ticks. A shared view need not be wrong.
- To test continuation, restrict to G(t) and G(t−10) both <0.5 m, and
  refit. Also count C ticks already satisfying that rise rule just before
  the earliest listed onset among the current other marks (same strict
  tick as above). Pressure or A up to t can include a response already
  underway. This forecasts only the remaining movement.
- Compare C against B and L overall. A tie or loss to either fails the
  prediction. Require strictly lower loss than both after every date
  deletion, on each full shifted, cleaned and restricted sample, and on
  marked ticks overall to retain a candidate. Otherwise any nominal win
  is inconclusive. Require ≥4 dates with marks and ≥4 with unmarked ticks
  for the main comparison, else report support only. No claim about
  biological absence, benefit of a particular sound shape or translation.

Test synthetic boundaries, axis invariance, cutoff and split isolation.
Independently rebuild eligibility, crossings and the main model comparison
from source with a different implementation. Save commands, checks,
misses and negative results. Stop after these tests. Next decisive
evidence would be verified arrivals and independent movement on new
synchronized tag pairs.
