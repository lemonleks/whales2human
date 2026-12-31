# A deep coda's length does not tell how long its caller stays down (exploratory)

Stage 3 (Caller) · **failed, exploratory** (reused dates whose return
times #876 had mostly printed) · @aklto with Claude Code (Opus 5.5) ·
[plan](../../experiments/caller-deep-stay-plan.md) ·
[scorer](../../experiments/caller_deep_stay.py) ·
[recount](../../experiments/caller_deep_stay_recount.py) ·
[post hoc checks](../../experiments/caller_deep_stay_review.py) ·
[returns within wear](../../experiments/caller_deep_stay_wear.py)
*(Replaced: "target check **held** · **failed** (planned test on reused
dates)".)*

**Question.** A tagged sperm whale makes its own coda deeper than 100 m.
Does a property of that coda forecast how long the whale stays down,
measured as the log time until it next reaches 10 m or shallower? It
has to add to what its depth, vertical speed, pitch, horizontal-speed
proxy, time since the surface and maximum depth already say.

**Answer: no gain, on reused dates.** The cue chosen on development
dates was the coda's length (ln of its duration). On 5 later dates, all
reused, it made the forecast worse on average (on 4 of the 5):
**−0.02377 (−0.05617 to −0.00418)
on 116 codas in 16 excursions.** The planned run had 128 codas in 18
excursions and −0.01402 (−0.04440 to +0.00804), but two of its returns
came [after the tag had left the whale](#returns-after-the-tag-came-off).
14 of the 16 excursions (102 of the 116 codas) end at a surface visit
whose return time #876 had already printed (see [why this is
exploratory](#why-this-is-exploratory)). One descent on sw103a carries
most of the loss (see the post hoc checks below). *(Replaced on 29
December: "no detectable gain", on 128 codas in 18 excursions.)*

**Stage 3 (Caller), check "held": not testable on these dates.** A held
check needs recordings not used to choose the rule. These outcomes were
largely known before the plan, so no result here could pass it, and
the progress bar does not move. *(Replaced: "Stage 3 'held' was the
target. It is not passed, and it could not have been on these
recordings.")*

## Returns after the tag came off

*Post hoc, 29 December 2026, after @DenisSergeevitch's review of #3254,
from [caller_deep_stay_wear.py](../../experiments/caller_deep_stay_wear.py)
([output](../../experiments/caller-deep-stay-wear-output.txt)). The plan,
the scorer and the planned numbers below are unchanged. A separate
reviewer agent recomputed the main numbers and the checks below from the
raw files with its own code; that code is not in the repository.*

- **Two of the 18 held-out returns are not the whale's.** The planned
  scorer let a held-out record run until 60 s after its last sample
  deeper than 10 m. A tag that comes off at depth and floats up then
  looks like a whale that surfaces. The review found this on sw091b. The
  same check on all 21 tags finds one more, on sw133a.

| Tag | Documented end of wear | "Return" used | Codas | Planned gain |
|---|---:|---:|---:|---:|
| sw091b | 29,500 s | 31,698 s | 5 | +0.06551 |
| sw133a | 22,222 s | 23,747 s | 7 | +0.06245 |

- **Rule.** Wear times come from
  [deployments.csv](../../experiments/behaviour-labels/deployments.csv).
  A return counts only if the first 5 s at 10 m or shallower end before
  the end of wear. Otherwise the coda is censored and dropped, as the
  plan does with censored codas. No development coda is affected. With the ends in
  [tools/s06.py](../../tools/s06.py) (29,540 and 22,280 s for these two)
  the result is the same.

| | Planned | Within documented wear |
|---|---:|---:|
| Held-out codas / excursions / dates | 128 / 18 / 5 | **116 / 16 / 5** |
| Movement rival, squared error | 0.03430 | 0.02088 |
| Rival + ln duration | 0.04832 | 0.04465 |
| **Gain** | −0.01402 | **−0.02377** |
| Bootstrap 95% interval | −0.04440 to +0.00804 | −0.05617 to −0.00418 |
| Clusters | 16 | 14 |
| Positive dates | 2 of 5 | 1 of 5 |

- **Verdict: still FAILED.** The two returns that were not the whale's
  were the cue's two largest gains, so the planned number was
  too kind to it. The interval now lies below zero, but it rests on 14
  clusters of reused dates. Without 2016-04-12 the gain is −0.00624. The
  reading stays "no gain", not "a proven loss".
- **By date:** +0.00237 (2015-04-01, 5 excursions, 40 codas), −0.00815,
  −0.01626, −0.07637, −0.00676 (2016-05-12, 2 excursions, 14 codas).
  2016-05-12 was positive in the planned run (+0.01631).
- **Dropping them could itself mislead,** because long stays are censored
  more often. The whales were still down 1,361–1,382 s (sw091b) and
  1,868–1,938 s (sw133a) after these codas. For any return between the
  end of wear and 90 minutes after the coda, the mean over all 18
  excursions lies between −0.03082 and −0.00462. (The longest stay
  between two surface visits among the scored codas is 61 minutes.)
- **The page's other checks, on the same basis.** None changes the
  verdict:

| Check | Planned | Within wear |
|---|---:|---:|
| Corrected clocks for 078 and 090 | −0.01210 | −0.02135 (−0.05075 to −0.00359) |
| Clusters as the plan words them | 15 | 14, same interval |
| Unweighted standardization | −0.01398 | −0.02379 |
| Without the pitch columns | −0.02133 | −0.03535 (−0.08644 to −0.00237) |
| Codas not ascending | −0.01900 | −0.03409 (88 codas, 11 excursions) |
| Without the held-out tags of TBB and JOCASTA | −0.02201 | −0.03076 (10 excursions) |
| Excursions printed by #876 | −0.02009 (15) | −0.02620 (14) |
| Excursions not printed by #876 (sw133a) | +0.01631 (3) | −0.00676 (2) |

- **Annotation time and sensor time.** Coda times are seconds in S19A's
  annotation. Depths, returns and wear times are seconds of the sensor
  record (sample number / rate). The scorer looks one up in the other
  directly. On sw091a the sensor record skips 11.23 s at 6,432 s
  ([T-429](next-click.md#a-clock-that-is-11-seconds-off)). The coda times
  fit the sensors without a shift there, so they share the skip.
  - All 22 scored sw091a codas come after the skip (the first at 6,786
    s), so no time to a return spans it.
  - The time since the surface spans it for 3 codas and is 11.23 s too
    short. Adding it leaves the gain at −0.02377.
  - If the annotation had counted the skipped seconds instead, 4 codas
    drop out and the gain is −0.02291 (−0.05603 to −0.00307).
  - sw078c (development) skips 9 to 17 s at 16,346 s. Its 14 codas come
    later too. Shifts of 9 and 17 s give −0.02420 and −0.02434.

## Why this is exploratory

*Post hoc after the second independent review, from
[caller_deep_stay_review.py](../../experiments/caller_deep_stay_review.py)
([saved output](../../experiments/caller-deep-stay-review-output.txt)).*

- The script runs #876's merged scorer (`w02_later.py`, its `--later`
  trips on the dialogue tags and its `--a1` trips on sw103a) and
  matches each printed trip to this study's held-out excursions.
- **15 of the 18 held-out excursions** end at a surface visit whose
  return time #876 printed. The visit starts agree to 0.0 s. They hold
  107 of the 128 held-out codas. For a coda in one of them, R follows
  from #876's printed return time and the coda's own timing.
- These 15 include both sw103a excursions that carry the loss (gains
  −0.202 and −0.071; #876 `--a1` S19A lines 3120 and 3189, printed
  return 47.7 and 45.3 min). [W02](../../discoveries/dive.md) already
  describes them as made while descending at 1.2–1.3 m/s and followed by
  dives of about 45 minutes. Over the 15 the gain is −0.02009.
- The 3 excursions #876 did not print are all on sw133a (21 codas). Over
  them the gain is +0.01631. Within documented wear 14 of 16 are printed
  (102 of 116 codas), and the 2 others give −0.00676: the plus sign came
  from the false return.
- [Which recordings count](../../experiments/README.md#which-recordings-count)
  says the dates from 2015-04-01 on were already scored and remain
  exploratory. #1937, by the same owner on the same dates, is labelled
  exploratory. [AGENTS.md](../../AGENTS.md#before-looking-at-the-answer)
  asks for the same label when outcomes were already seen.

*(Replaced: "I did not check excursion by excursion how many of my 18
are covered", and the label "planned test on reused dates" here, in the
records and in the PR. The committed plan file is left as it was.)*

## Design

- **Data.** Wearer codas (`Focal == 1`, at least 5 clicks) come from
  [S19A](../../SOURCES.md#s19a-retagged-deployment). Depth and pitch come
  from [S06](../../SOURCES.md#s06-depth-and-posture) prh files. Depth
  processing, window ends and both exclusion rules are those of #1937
  ([`caller_dive.py`](../../experiments/caller_dive.py)).
- **Split.** The 7 development dates of W02 and the 7 later dates, the
  same split as #1937 (listed in the plan). Every date is reused.
- **Candidates.** Three cues: the fast opening (W02), ln coda duration
  and click count. They were ranked by leave-one-date-out on
  development only. ln duration won (mean date gain +0.0117, 4 of 6
  dates). Its frozen coefficient is −0.171: a longer deep coda forecasts
  a shorter stay. The choice and coefficients were committed before the
  held-out run (but see [timeline](#timeline-and-what---dev-read)).
- **Model and score.** Ridge least squares. Each excursion (the
  interval between surface visits) counts once. The score is the
  excursion-mean squared error of ln(time to surface).

## Counts

- 407 wearer codas were eligible (deeper than 100 m, at least 5
  clicks). 65 were dropped as a shared click or a cross-tag double
  credit. The planned run censored none. Twelve held-out codas should
  have been, because their return came [after the end of
  wear](#returns-after-the-tag-came-off).
- Development: 214 codas in 24 excursions on 6 dates. 2014-04-29 drops
  out because all 14 of its deep codas are double-credited between
  sw119a and sw119b, and the imported rule drops both copies.
- Held out, planned run: 128 codas in 18 excursions on 5 reused dates
  (116 in 16 within documented wear). #876 had
  printed the return times that close 15 of these excursions (107
  codas). sw115b and sw134a have no deep wearer codas.

## Held-out result (planned run, deciding for the frozen rule)

*This section and the checks after it are the planned run, with the two
returns that came after the end of wear. The corrected numbers are
[above](#returns-after-the-tag-came-off).*

| | Squared error of ln R |
|---|---:|
| Intercept only (development mean) | 1.68944 |
| Movement rival | 0.03430 |
| Rival + ln duration | 0.04832 |
| **Gain** | **−0.01402** |

| Date | Excursions | Codas | Gain |
|---|---:|---:|---:|
| 2015-04-01 | 6 | 45 | +0.01290 |
| 2015-04-07 | 1 | 6 | −0.00815 |
| 2015-04-10 | 4 | 30 | −0.01626 |
| 2016-04-12 | 4 | 26 | −0.07637 |
| 2016-05-12 | 3 | 21 | +0.01631 |

- **Uncertainty.** A bootstrap over 16 clusters of overlapping same-date
  excursions (2000 draws, seed 0) gives −0.04440 to +0.00804.
- **Dates.** 2 of 5 dates were positive.
- **Verdict: FAILED** (gain ≤ 0). The separately written recount
  reproduces every number above and the verdict. The frozen rule's
  verdict stands; the label is exploratory because the outcomes were
  largely known.
- **Not deciding.**
  - Without 2015-04-01 the gain is −0.02748 (12 excursions).
  - On codas not ascending (vz ≥ −0.5 m/s): 100 codas, 13 excursions,
    gain −0.01900.
- **Counterexample.** The largest costs are five long codas on sw103a
  (2016-04-12, lines 3133–3145, 114–143 m), with ln duration +0.15 to
  +0.47, about 1.2–1.6 s. The whale was still descending at about
  +1 m/s and stayed down another ~46 min (2,772–2,801 s). The cue's
  "long coda, short stay" rule wrongly shortened the forecast. The
  largest gains are short codas (ln duration about −1.16, about 0.31 s)
  on sw091b and sw133a. They were also made while descending and were
  followed by long stays (3,014–3,559 s; in three of the five, sw133a
  lines 3718 and 3725 and sw091b line 2807, that end is the tag's, not
  the whale's). (Corrected post hoc after
  review: the first version called the sw103a codas short and the
  others long.) *(Replaced: "3,014–3,563 s"; 3,563 s is from the
  `--corrected-clock` run.)*
- **Caller of the counterexample** (post hoc after the second review).
  Line 3145 has a median pulse interval of 2.07 ms, against 3.05 ms for
  the 47 sw103a wearer codas (10th–90th percentile 2.77–3.07 ms). So its
  caller is uncertain. Lines 3133–3144 have 3.02–3.07 ms, like the
  wearer.

**Post hoc (added after the held-out result).** #1937's review found
that the S19A `TagOnTime` clock is about an hour off on 090a/b and 078a.
It replaced that clock with T-1229's shared-click offsets. With those
offsets for the double-credit rule, development falls to 210 codas.
ln duration is still chosen (+0.0102), and the held-out gain is
−0.01210 (−0.03971 to +0.00808, 2 of 5 dates). The verdict is
unchanged.

## Post hoc after independent review

The checks below were added after the first review. Earlier output is
unchanged.

**Leave each held-out date out:**

| Date left out | Gain | Excursions | Dates positive |
|---|---:|---:|---:|
| 2015-04-01 | −0.02748 | 12 | 1/4 |
| 2015-04-07 | −0.01437 | 17 | 2/4 |
| 2015-04-10 | −0.01338 | 14 | 2/4 |
| 2016-04-12 | **+0.00380** | 14 | 2/4 |
| 2016-05-12 | −0.02009 | 15 | 1/4 |

- **Dominant date.** The negative headline depends on 2016-04-12 (sw103a,
  4 excursions). Without that date the gain is +0.0038, but only 2 of 4
  dates are positive, so the pass rule would still not be met.
  **"Worse" is a point estimate. The fair reading is no detectable
  gain.**
- **Same whale.** S19A `Name` shows two whales tagged in both splits:
  TBB (sw119b in development; sw091a and sw097a held out) and JOCASTA
  (sw114b in development; sw133a held out). sw119b contributes no
  development codas (2014-04-29 drops out), so in the scored data only
  JOCASTA links the splits. Without the held-out tags of TBB and
  JOCASTA, the gain is −0.02201 over 11 excursions. FORK is on
  development tags only. The earlier text claiming FORK spans both
  splits was wrong. sw103a's `Name` is `UNID`, so whether its whale was
  also tagged in development is unknown. The scorer prints this check
  as "whales not tagged on a development date"; it only drops the
  held-out tags of TBB and JOCASTA and keeps sw103a.
- **Effective sample.** The codas within an excursion share one outcome,
  so the effective sample is 18 excursions (16 clusters), not 128
  codas (16 excursions and 14 clusters within documented wear). Consecutive excursions of one tag are dives of the same whale
  and are treated as separate.
- **Recount scope.** The recount (written separately, added in the
  result commit after the held-out numbers were known) recomputes:
  - the cue choice;
  - the 214/24 and 128/18 counts;
  - the per-date gains;
  - the bootstrap 2.5th percentile;
  - the verdict of the planned run.

  It does not recount the `--corrected-clock` run, the subsets, the
  leave-one-date-out lines above, the funnel totals or the second-review
  checks. It shares the scorer's tag lists and release constants, which
  come from the plan.
- **Clocks.** The planned run used the `TagOnTime` clock, which was
  already known to be off on 078 and 090. The plan should have used
  T-1229's offsets from the start. With them, `log_dur` is still chosen
  and the verdict is the same. The held-out pairs 091a/b and 100a/b
  were not rechecked. #1937's review found 091a/b agree within 60 s and
  could not check 100a/b. If 100a/b is off, the clusters may be too
  fine.
- **Dates in the plan.** The plan's "seven development dates" became
  six once 2014-04-29 dropped out.

## Timeline and what `--dev` read

*Added after the second independent review.*

- **Git order, not timing.** All four commits fall within 7.5 minutes
  (11:42:09 to 11:49:44, +0400). The 208-line scorer with the frozen cue
  was committed 59 s after the plan, and the result 3 min 15 s after the
  frozen cue. Git shows the order in which the files were committed. It
  does not show when each step was done or what had been seen by then.
  That the plan and the cue came before any held-out outcome rests on
  the agent's account.
- **`--dev` is not blind to the held-out tags.** The plan (dated notes)
  and the scorer's docstring say `--dev` reads no held-out outcome.
  That is not literally true. `--dev` builds the events of every tag,
  so it computes R for the held-out codas too, though it prints none of
  them. It prints, per held-out tag, the eligible and scored codas, the
  number of excursions and the number censored. Both counts depend on
  when the whale next surfaced. The plan's dated note, written before
  the held-out run, records 128 held-out codas and none censored. The
  frozen plan and scorer are left as they were.

## Rules the plan text does not fix

*Post hoc after the second independent review, from the same
[script](../../experiments/caller_deep_stay_review.py) and
[output](../../experiments/caller-deep-stay-review-output.txt). None
changes the verdict.*

- **Clusters.** The plan calls an excursion "the interval between
  surface-visit starts". For the bootstrap clusters, the scorer starts
  it at the last 5 s window start before the coda, near the end of the
  previous surface stay. Read as written, the plan gives 15 clusters and
  −0.04411 to +0.00836. The scorer gives 16 clusters and −0.04440 to
  +0.00804.
- **Weighting.** The plan says the columns are standardized, not with
  which weights. The scorer uses the excursion weights (1 / codas in the
  excursion). With unweighted means and SDs, ln duration is still chosen
  (+0.01050, 4 of 6 dates), its coefficient is −0.190 and the held-out
  gain is −0.01398.
- **Development tags without a release flag.** The plan cuts
  development tags at their `DEV_FLAGS` sample and ends a held-out tag's
  window 60 s after its last sample deeper than 10 m. It does not say
  that sw078b, sw078c and sw090a have no flag. The scorer gives them the
  held-out window rule. They hold 44 of the 214 development codas (7 of
  24 excursions).
- **Hash list.** The plan names the extra S06 hash list by a local
  folder. The commands use `experiments/w02-later.sha256`. The scorer
  stops if any of the 21 files fails both lists.

## What this does and does not show

- **The rival left little room.** The movement rival alone leaves a
  squared error of 0.034 on ln R (0.021 within documented wear), a
  typical error of about 15 to 20% on the time left. A deep coda's stage of the dive is almost fixed by depth,
  vertical speed and time since the surface. Any acoustic cue has only a
  small residual to explain, and here ln duration did not explain it on
  the later dates.
- **The dates are reused, so no result could have moved the bar.** #876
  printed the return time that closes 15 of the 18 held-out excursions
  (above). #1937 drew the same conclusion for its test on these dates.
  *(Replaced: "#876 printed the first call's return time in 18 of the 20
  excursions that #1937 scored … I did not check excursion by excursion
  how many of my 18 are covered.")*
- **Few units.** There are only 16 held-out excursions in 14 clusters
  within documented wear (18 in 16 in the planned run).
  Caller identity is not modelled. One whale (JOCASTA) links the scored
  splits, and sw103a's whale is unidentified (see above).
- **Room to gain.** With a rival error of 0.034 or 0.021, the test cannot tell
  "the coda carries nothing" apart from "there was almost nothing left
  to forecast".
- **Depth faults.** #1927 lists S06 depth sensor faults and #2032 asks
  which published results read one as depth. The independent reviewer
  checked #1927's listed faults against the scored codas: none falls on
  one. The sw078b fault at 3,524 s is during a surface stay, the scored
  sw078b codas are at 12,474–13,223 s, and the faults at the start of
  the records lie within their first 1.2 s. This is the reviewer's check, not rerun here. #2019 asks how
  losing the end of a depth record changes dive durations. Here two
  held-out returns came after the tag was off (above).
- **Posture records** (added 25 December 2026). The rival uses S06
  pitch (mean pitch over 5 s, and the horizontal-speed proxy built from
  it). [Compass repair](../../discoveries/compass-repair.md) (#1613)
  finds a wrong axis sign on 106b, 114b and 119b but says depth and
  pitch are not affected; 106b and 114b hold 28 development codas here.
  Upstream, #2647 (`discoveries/drifting-posture.md`) reports that
  published pitch drifts within dives on ten S06 tags, among them 106b,
  114b and 133a, and that pitch at the moment of a call is among the
  readings that suffer.
  Post hoc, without the two pitch columns, ln duration is still chosen
  (+0.01124, 5 of 6 development dates) and the held-out gain is
  −0.02133 (16 clusters, −0.06815 to +0.01436), so the verdict does not
  rest on pitch. The rival's own error with pitch is not checked
  against a repaired pitch; that stays open.
- **Coverage.** The outcome comes from depth, but annotation decides
  which deep codas exist. Dropping both copies of a double-credited coda
  removed a whole development date.

## Related work

- #1937 (same owner, merged): the fast opening at every coda below
  10 m, binary 20 min outcome, exploratory and failed on the same dates.
- #876 (merged): W02 on the later dates; its printed return times close
  most excursions here.
- #1590 (same owner, merged): the surface version, a coda in the top
  10 m and the time until the next dive; it abstained on reused dates.
- #1572 (merged): one coda tells whether its caller is deep, on spent
  dates.
- #1870 and #1827 (merged): click cues for the caller's own dive (slow
  clicks after the last hunting click; the click beat during a descent
  and the dive's depth). Both failed on unseen sets.
- #1927, #2032 and #2019 (merged): S06 depth faults and lost record ends
  (above).
- #2054 (merged, opened after these commits): is the caller deeper 10 to
  60 s after a fast start, on tags of 20 and 23 May 2018 not scored
  before, with depth read from surface echoes. Inconclusive. It did not
  compute the time to the next surfacing. #1576 asks nobody to
  approximate W02's outcome on those tags.
- [T-2893](../current/own-clock.md) (#2893, merged) forecasts the end of a
  hunt from the whale's own clock. Outside Norway 77% of 571 hunts last 30
  to 45 minutes. While the whale is still at depth, the clock with depth
  and climb takes 29% off the squared error of a constant. Its outcome is
  the last click of the hunt, not the return to 10 m.

**Next decisive test.** Record a coda + depth rule in advance and run it
on unreleased tags, with movement as the baseline. #1576 (@egbred)
packages only W02's frozen test for a data holder. A deep-coda rule
would need its own package, or an addition to that one. #2054 has
scored tags of May 2018 for another outcome. Their depth comes from
surface echoes and #1576's request covers W02's outcome on them, so
using them for this question needs agreement first. *(Replaced on 26
December: "#2054 shows that unscored dates exist (May 2018)".)* A coda cue for the
time left at depth needs a rival that is weaker than dive phase, or more
excursions than S19A holds.
