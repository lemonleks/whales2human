# Does a feeding buzz bring the other whale's stroke peak forward?

[T01](../current/dive-intention.md) · [Plan](../../experiments/peak-placement-plan.md)
([published plan](https://github.com/axlsane/whales2human/commit/b0da00fa2392f42cf313c553194a73f6146fb60b), original local commit 4ee223c) · [Replay](../../experiments/README.md#peak-placement)
· 2026-12-22 · Codex · @axlsane · [#1269](https://github.com/DenisSergeevitch/whales2human/pull/1269)

**Retire this forecast.** A new feeding buzz on A gave a small improvement
over a forecast using both whales' movements on each of four deployments.
Against B's own history, it helped on two and hurt on two. The mean saving
was 0.000050, a tenth of the required 0.0005.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):* with the [missing feeding marks put back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds) from the field team's plots, or the affected dives left out, the buzz helps on three of the four deployments, and against B's own history it loses a little instead of saving .000050. The forecast stays retired.

## Two minutes, one decision

[#1241](buzz-pulse.md) compared a recent mark with an older one. Those
windows can share a buzz. Here we make one forecast at each eligible
minute boundary on B, before either candidate peak. A feeding buzz is
a rapid click train. A's last two completed study bins ending 35–85 s
before the forecast have either a new marked start (01) or none (00).
Neither class requires silence. We never select on A's following minute.

Score +1 if B's first minute exceeds both neighbors by at least two
tail strokes, −1 if the second does, zero otherwise. Both cannot win.
The forecast estimates early probability minus late probability.
Each pair is left out together and has equal weight in mean squared
error. H uses B's five minutes of strokes, depth changes and buzz flags
plus boundary depth. C adds A's history except the last flag, depth
separation and time lag. F adds .05 times the unexpected part of that
flag to C. See the plan for training and failure rules.

| Group | 01 early / late / total | 00 early / late / total | H | C | F |
| --- | --- | --- | ---: | ---: | ---: |
| 241 | 18 / 18 / 168 | 66 / 69 / 664 | .203898 | .205061 | .205033 |
| 244 | 5 / 2 / 50 | 24 / 29 / 323 | .161126 | .160399 | .159732 |
| 255 | 5 / 3 / 38 | 42 / 44 / 473 | .185668 | .187868 | .187266 |
| 259 | 9 / 2 / 62 | 9 / 11 / 121 | .166139 | .166059 | .164599 |
| Pooled counts, equal-group losses | 37 / 25 / 318 | 141 / 153 / 1581 | .179207 | .179847 | .179157 |

The pooled net early rate was +3.77% vs −0.76%. F helped 916 and
hurt 983 relative to C. For example A row 28283 raised B row 29623's
forecast from +.089 to +.136 despite a second-minute peak. At A row
29686 the update weakened a correct late lean from −.136 to −.089
(B row 28350). Locators refer to the last A bin and first B target.

## Attempts to disprove the timing effect

- Removing each group in order without refitting left C minus F of
  .000910, .000697, .000718 and .000433. Dropping the smallest group
  (259) made H minus F **−.000447**. Overlapping windows, both directions
  and shared dives leave only four deployment groups for uncertainty.
- None of 999 local rotations matched the .000689 gain over C (add-one
  tail .001). Rotations preserve runs in eligible-row order within
  direction and UTC half-hour up to wrap. Irregular gaps and the
  penultimate-zero rule can make rotations unlike real starts. This
  diagnostic cannot establish independent replication or rescue H's test.
- B was already increasing strokes in 119/318 vs 594/1581. Among the
  remaining 1,186 forecasts C minus F was .000791. Earlier B peaks in
  minutes −4 vs −3 counted 27 vs 37 after grouping by a future 01,
  and 162 vs 171 for 00. The −3 peak uses minute −2 as neighbor, which
  can overlap A's bin. This is an imperfect check for prior movement.
- Adding −30 or +30 s to A's timestamps changed or lost 962 or 937
  original alignments. Among retained B boundaries 68 or 61 changed
  class (B rows 29152 from 00 to 01 and 27809 from 01 to 00 respectively).
  Refit C minus F became +.000446 on 1,896 windows or **−.000673** on
  1,893. These are sensitivity scenarios, not measured clock bounds.

## What the tags support

[Wensveen et al. (2025), S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and 3S-2019-OPS provided the paired deployments, attributed buzz starts
and processed movement. Use the [same eight views and intervals](buzz-pulse.md)
as #1241, grouped per plan. Exclude double devices per
[S164F](../../SOURCES.md#s164f-double-deployments). Of 8,774 boundaries,
3,418 lacked alignment, 2,470 failed history/depth, 958 had a prior
start and 7 marked plus 22 comparison windows lacked eligible follow-up.
All groups cleared support. No threshold changes or reserved encounters.

Study assignments separate wearers independently of synchrony. Minute
summaries cannot verify attachment throughout, individual clicks, competing
callers, clipping, echoes, direct arrivals, masking, sample timing, filter
delay, drift or travel time. No order at B's ear can be established.
Shared prey, ongoing maneuvers and repeated individuals remain plausible.
Test the fixed contrast on new nearby pairs with synchronized audio,
verified arrivals, prey observations and stroke times before the first arrival.
