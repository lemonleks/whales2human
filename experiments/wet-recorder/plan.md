# Does a wet recorder make departures comparable?

29 December 2026 · @khakhulin with OpenAI Codex · exploratory audit,
before computing the new tables. Base 41b775ac.

[T-1577](../../theories/current/next-move.md) saw no deep departures after
a listing on the other, submerged recorder, against 4.0 expected among 31
departures after the gap repair. [Its earlier output](../next-move/output.txt)
already shows how uneven the opportunity can be. In the 60 s comparison
142 of 172 marked rows but only 2 of 31 event rows have that recorder
shallower than 50 m throughout. [T-2863](../../theories/current/dive-risk.md)
found future-dependent eligibility in the pooled forecast. It used a
**local** recorder in its reissue (0 deep crossings in 259 marked ticks).
[T-3735](../crossing-pressure/README.md) used another pressure trace to
check shallow crossings.

On those same dives I will test whether preserving the other recorder's
depth regime and date in the **same** wet-recorder comparison removes at
least half its expected coincidences, then check the empty deep cell with
the other recorder on the forward schedule. A large expectation that
survives would count against the first explanation. Neither test establishes
what a whale heard.

## Material already seen

All data are reused. No reservation, new training, independent encounters
or claim of a missing response. See [file pins](inputs.sha256) and
[repository pins](repo.sha256). [S06](../../SOURCES.md#s06-depth-and-posture)
Jacobs et al. v2 pressure p and fs, CC BY 4.0, and
[S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag et al.
aab40e2, Tag, Focal, TsTo and Duration, link only. Dominica Sperm Whale
Project fieldwork. Only summaries will be published. Keep simultaneous
views together. Recording days can share animals and social groups.

A is the other recorder, B the whale with the measured departure. The
paired panel from T-1577 uses 2014 day 119ab, 2015 days 061bc, 078abc,
090ab, 091ab and 2016 day 133ab. The additional T-1593 tags are 2014
106ab and 114b, 2015 085a, 097a and 100ab, 2016 103a, 115b and 134a.
Use these only to verify and account for the full T-2863 denominator.
No new anchor inferred from the events. [Known faults](../../tools/known-faults.md)
include skipped seconds, attachment, pressure spikes and missing or
contradictory labels. Use deployment codes, not date strings or wall clocks.

## 1. Where did the expected departures come from?

Reproduce [hearing.py](../next-move/hearing.py), first 60 s comparison,
through [gap.py](../next-move/gap.py). Stop if the corrected count,
one-decimal expectation or reference simulation (seed 5, first 1,999
independent row draws) fails to reproduce 0/31, 4.0 or .019.
Do not repair this historical population in place.

* Sample p at nearest even-rounded s fs for integer s from zero up to but
  excluding floor((N−1)/fs). In paired order add seconds (0,1870.17),
  (0,3833.84), (0,1224.22,2466.84), (0,1449.72), (0,2011.47), (0,109.28).
  End 078c before 16346. Add 11.23 on 091a after 6432, round pressure
  times to nearest even second, hold last through the hole. Do not round
  shifted marks. Use the [T-1577 constants and rules](../next-move/next_move.py).
* Deep runs are contiguous ≥10 m peaking ≥200 m, start index >60,
  with a return <10 m. From return b to next start e where e−b>60 take
  t=b+60,b+70,… through min(e,b+2400). Event if e<t+10. Keep ordered
  same-day pairs with A pressure at t and t−5 and at least one such
  event in overlap. Keep ticks where A has a listing table with marks
  and at least 50 samples ≥2 m over t−59 through t (missing counts zero).
  Cue = any A start in (t−60,t]. No requirement for B to list it.
* Use frozen [model.json](../next-move/model.json), leave, originally
  trained using [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)
  Irvine et al. 2019 CC0, no new Gulf fit. In order use 1, log age,
  positive parts above log of 120,240,360,480,600,900, prior and mean
  prior log inter-dive durations (clip durations to [60,2400], include
  short spells, center logs at mean log knot, both zero at first),
  first flag, log(1+nonnegative depth), 30 s slope. Add companion
  coefficient if A ≥10 m, last <10 m within 120 s and 5 s slope >0.3 m/s.
  Use the original global intercept shift matching the event total.
* **Primary.** On identical rows and fixed logits, recalibrate just the
  intercept in each date × A depth cell (any sample ≥50 m during those
  same 60 s vs none, the earlier hearing.py split). Sum fitted probabilities
  on marked rows, compare with the global expectation. Solve for the
  cell event total to 1e−9 or better, assigning 0 or 1 in pure cells.
  The hypothesis passes at a ≥50% fall, chosen to mean a majority of
  the original expectation. Show date alone and depth alone, per-date
  results and range refitting after dropping each date. This uses
  outcomes to diagnose calibration, never as a prospective score.
* Challenges, fixed now. Also split by B's seconds since ≥10 m at t,
  bins [0,1), [1,60), [60,180), [180,420), [420,∞), following
  [review.py](../next-move/review.py). Report the original expectation
  where B is already ≥10 m from a run begun strictly before t, as in
  T-2863. Finally condition on ordered pair × B return × A depth
  class, tabulate event cells with both cue states and report the
  expected hits placing the one event among ticks proportional to
  original odds within its cell. Leave no-event cells at zero.
  Treat this as a support check. An event ends observation.
* Repeat the global and primary expectation for Focal=1 on A and
  all A starts displaced back in the lookup by 300 s, (t−360,t−300].
  Keep the original denominators even if that earlier list is empty.
  Print the count with complete earlier A pressure history separately.

## 2. Was the listener's recorder the only reason for the zero?

Use [T-2863 issue and outcome rules](../dive-risk/risk.py).
Reconstruct on native seconds as above, within [on,off) from
[deployments](../behaviour-labels/deployments.csv), 078c cut as above,
091a reset at 6433. Omit 061c as B (no local table). After each completed
deep run as defined above using segment indices, issue at ages 60 through
2400 by tens since latest return if ≥300 samples available, depth at
t−1 <10 and t inside segment. Do not require another dive. Score only if
through t+609 available. Count any start ≥10 m in [t,t+10) from <10,
deep if that run reaches 200 by start+600. Local cue = any same-segment
end TsTo+Duration in (t−61,t−1]. Verify 8,334 issued, 8,269 scored,
100 deep, 259 marked, nine marked crossings and no marked deep starts.

* Compare on those same B ticks with a second clocked tag A in the
  paired panel, excluding 061c as A. Require [t−61,t−1] mapped into a
  single attached segment of A using the offsets above (after the 091a
  reset add 11.23). At fractional seconds use the last sample at or
  before each mapped time. Require ≥50 of A's 60 seconds t−60 through
  t−1 at ≥2 m. Keep the ordered pair as the unit, report distinct
  B ticks too. Count **any** A end on that same clock and interval
  (t−61,t−1], then only A ends labelled focal. Count deep events and
  shallow-only crossings with A present but no local cue. One such
  deep event overturns the descriptive zero on that view. It cannot
  prove an unlisted copy or identify a caller.
* Also give A-only deep counts for ±3 s added to A's offset, recomputing
  eligibility (stress, not guaranteed bounds), and a shift to
  (t−361,t−301] with availability reported. No B trace after t−1
  enters eligibility. Report A-only opportunities where B was already
  descending (>0.3 m/s over 5 s at t−1) and the counts by date.
  Recheck with every paired deployment with a flagged pressure sample
  in either last minute removed at that tick, using inclusive
  [fault intervals](../pressure-faults/faults.csv).
* Counts by window, never by number of labels or recorders as independent
  trials. Any end includes ambiguous labels. Two tags can hear the same
  source or echoes. Focal can follow level, 133b has no focal labels,
  and pressure does not prove sound coverage. Neither propagation nor
  the actual first movement is bounded.

## Checks and stopping rule

Independently rebuild the historical expectation, primary comparison
and paired deep and cue counts from source using different event extraction
and summation. Test boundary seconds, shifts, history-only issue, pure
cells and mismatched pins. Check a clean replay. If fewer than two dates
support a comparison, call it sparse, never an exclusion. Repeated
ticks and bouts preclude treating the reference simulation as a field
test. No power claim or new listener rule. An actual response test needs
new synchronized, independently identified pairs and audited listening
coverage. No progress-bar change.

### Implementation note, 29 December, still before scoring

For #4928 also show the primary comparison after removing all 078 and
091 pair rows together (the 078b spike above 200 m, the 078c cut and
the 091a gap). As a separate check keep only ticks where both tags'
[t−60,t] samples are in the same attached segment, as defined in section 2
on the rounded historical axis. These are exclusions, not a new fit
of the Gulf coefficients. For the forward older control require the
earlier end to be in the same A segment, flag incomplete history.
The A shift changes only the A map. Use both local and A time scales
when checking fault overlap with [t−60,t−1].
