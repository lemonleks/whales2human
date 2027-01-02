# T-5605 · Which usual chance comparisons for onset tests on tag records give 5% false alarms when 5% is meant?

**With nothing a listener could have heard, a bootstrap of encounter means against zero calls a change in buzzing in 14.4% of studies of 7 encounters and in 7.5% of studies of all 29, where 5% is meant.** Turning the cues, sliding the record or matching a third of the hunt sits nearer 6%, and several of those intervals still lie above 5%. A sign test is too strict (2.4% and 2.9%). A fresh stranger, counted as one more chance set, stays at 5.2% and 5.3%.

**When each hunt of the stranger is laid onto the same-numbered hunt of the listener, and still nobody responds, the click score is the one that breaks.** After minus before against zero calls a change in clicking in 80.8% of studies of 7 encounters and in 99.8% of studies of all 29. The mean lean is 3.6 fewer seconds of clicking in the two minutes after the cue than in the two minutes before. Slides, a turn inside the hunt, and a matched third of the hunt do the same. A fresh stranger stays at 5.0% and 5.3%. On the buzz count in that world a long move is moderately high (about 8 to 10%) and a short clock error is a little low.

A cue placed at the end of the listener's own hunt is called by almost every comparison in every study. The ends of the listener's other hunts go the other way: they call that cue in about 1% of studies.

**Matched controls depend on how the band is counted.** The plan counts a chance set as far when it is farther from zero than the cue. Counted by the side of the chance sets the cue falls on, [a reading added after the run](#the-same-bands-counted-by-the-nearer-side), a matched third of the hunt calls a change in buzzing in 13.4% and 13.5% of studies by the clock, where the plan's count gives 6.3% and 6.5%. A turn inside the hunt goes from 0.8% to 16.8% with hunts aligned. Turning or sliding the whole record, and a fresh stranger, come out the same under both counts.

A silence on one buzz in five, held to a cut that really is 5%, is found by a fresh stranger in 37.8% of studies of 7 encounters and in 95.1% of studies of all 29, when the cue is a time of day. With hunts aligned, the same silence is found in 71.1% and in 100%. This is a check of methods. No published result was rescored. A comparison that is too generous does not make a finding wrong, and one that holds does not make it right.

@lari4 · [#5605](https://github.com/DenisSergeevitch/whales2human/pull/5605) · T-5605 · Grok wrote the plan, the program and this page from a brief. Claude supervised the run, reran the program with the same output, recounted four cells with [a second program](#what-was-recounted) and added the second count of the bands. No person has recounted. Exploratory: every one of these records was used by earlier pages, and the real companions' buzzes were tested in T-2061, T-2066 and T-1655 on an overlapping source. This page does not rescore those results. [Plan](../experiments/tag-onset-bench/plan.md), public in `fdefbdeda7` before any program of this task. [Output](../experiments/tag-onset-bench/output.txt).

An *onset test* asks whether a tagged whale's hunting changes in the two minutes after a cue, compared with the two minutes before and with a chance comparison. The cue here is the start of a buzz marked on another tag. That other tag is always from a different encounter, so the listener cannot have heard it. [T-1674](null-bench.md) measured the usual comparisons for coda exchanges. [T-4217](onset-bench.md) and [T-4582](onset-state.md) did it for onset tests on bottom-recorder hunting records. This page is that question on tag records, the step named in the rows of [T-2805](../theories/current/chance-summary.md) and of [T-4217](onset-bench.md).

## The table

2,000 studies with nothing there in each cell. "Found" is p ≤ .05, two-sided, with 95% Wilson limits. **Bold: the lower limit lies above 5%.** Shares below are rounded to 0.1 point. The bold follows the unrounded limit in the output. A rate whose upper limit lies below 5% is too strict; those cells are left in ordinary type. A fresh stranger is the reference. Every p ≤ .10 rate is in the [output](../experiments/tag-onset-bench/output.txt).

The score is the mean of encounter means. One comparison, Mp, weights every cue of the study equally. A band of 200 chance sets counts the observed score as one more set, p = (k + 1) / 201. Ties, and a chance set with no cue left, count as far from zero. The one more set is how [T-1674](null-bench.md) counts. It is not the count [T-4217](onset-bench.md) first printed, which is 12 of 201 for a fair band. "Far from zero" is this plan's own rule, and it is not the only one in use: [the same bands counted by the nearer side](#the-same-bands-counted-by-the-nearer-side) are below.

### Buzz starts

W0 keeps the stranger's time of day. W1 maps the stranger's k-th hunt onto the listener's k-th hunt and keeps the cue's fraction along the hunt. Extra hunts are dropped, not cycled. Size 7 draws 7 encounters with replacement, the size of the seven dates in [T-2061](../theories/failed/towards-buzz.md). Size 29 uses each qualifying encounter once. A study of 7 encounters has about 1,230 buzz cues by the clock and about 1,410 with hunts aligned. A study of all 29 has about 5,100 and about 5,850. An encounter with no cue left abstains. By the clock 6.92 of 7 and 28.7 of 29 encounters have a cue on average, and with hunts aligned all of them do.

| | Comparison | W0, 7 encounters | W0, all 29 | W1, 7 encounters | W1, all 29 |
| --- | --- | ---: | ---: | ---: | ---: |
| Zb | After minus before, bootstrap of encounters | **14.4%** (12.9–16.0) | **7.5%** (6.4–8.7) | **13.7%** (12.3–15.3) | **6.2%** (5.2–7.3) |
| Zf | The same, sign flips of encounters | 4.0% (3.2–4.9) | 4.9% (4.0–5.9) | 4.2% (3.4–5.1) | 4.1% (3.3–5.1) |
| Zs | The same, sign test | 2.4% (1.8–3.2) | 2.9% (2.2–3.7) | 1.8% (1.3–2.5) | 2.4% (1.8–3.1) |
| Ta | Cue series turned, every shift | 5.8% (4.9–7.0) | **6.2%** (5.2–7.3) | **9.1%** (7.9–10.4) | **8.2%** (7.0–9.4) |
| Tn | The same, shifts within 60 s left out | **6.2%** (5.2–7.3) | **6.2%** (5.2–7.3) | **9.6%** (8.3–10.9) | **8.8%** (7.6–10.1) |
| S2 | Whole record slid by 2 minutes or more | 5.7% (4.8–6.8) | **6.3%** (5.3–7.5) | **9.4%** (8.2–10.8) | **8.0%** (6.9–9.3) |
| S20 | Whole record slid by 20 minutes or more | **6.0%** (5.1–7.2) | 5.7% (4.7–6.7) | **9.6%** (8.4–11.0) | **8.0%** (6.8–9.2) |
| Ck | Clock wrong by 2 to 20 minutes | **6.2%** (5.2–7.3) | 5.9% (4.9–7.0) | 4.0% (3.2–4.9) | 3.4% (2.6–4.2) |
| In | Turned inside each hunt or gap | 5.7% (4.8–6.8) | **6.1%** (5.1–7.2) | 2.9% (2.2–3.7) | 0.8% (0.5–1.2) |
| Me | Matched third of the hunt, encounters | **6.3%** (5.3–7.5) | **6.5%** (5.5–7.7) | **7.2%** (6.2–8.5) | **6.0%** (5.1–7.2) |
| Mp | The same controls, cues pooled | 3.2% (2.6–4.1) | 3.0% (2.3–3.8) | 5.5% (4.6–6.6) | 5.5% (4.6–6.6) |
| Oh | Same point in the listener's other hunts | **6.3%** (5.4–7.5) | **7.2%** (6.2–8.5) | 5.6% (4.7–6.7) | 5.1% (4.2–6.2) |
| Rf | A fresh stranger | 5.2% (4.4–6.3) | 5.3% (4.4–6.4) | 4.2% (3.4–5.1) | 4.5% (3.6–5.4) |

The plan, written before any run, expected every buzz comparison in W0 to hold except the sign test at size 7. The table does not, and no threshold was moved after the run. The bootstrap is too generous at both sizes. Sign flips are too strict at size 7: the upper limit is 4.9%. The sign test is too strict at both sizes, not only at 7. At size 7, leaving out the shifts within 60 s, a slide of 20 minutes or more (6.05% before rounding, lower limit 5.09%), a clock error of 2 to 20 minutes, a matched third, and the same point in other hunts are too generous, by about one point. At size 29 every turn and every slide is too generous except a slide of 20 minutes or more. A matched third and the same point in the other hunts are too generous as well. A short clock error holds. Pooling every cue is too strict (3.2% and 3.0%). The reference holds at both sizes. That was a stopping check: 105 of 2,000 and 106 of 2,000, and 5% lies inside both intervals.

In W1 the plan left two branches, because the within-hunt pattern of buzzes was not looked up before the run. The buzz score follows neither branch in full. A long move is too generous. A clock error of only 2 to 20 minutes, and a turn inside the hunt, are too strict. The same point in the other hunts holds, and so does a fresh stranger. The mean buzz score is about zero in both worlds (between −0.001 and +0.002).

At p ≤ .10 a few cells change side. By the clock at size 7, sign flips hold (10.2%) and a turn inside the hunt is too generous (11.4%). A fresh stranger at size 29 holds at .05 and is too generous at .10 (11.5%). The output has the rest.

### Seconds of clicking

The same studies and the same cue times. The score is seconds of regular clicking after the cue minus seconds before. A buzz is not counted as clicking. The intervals of regular clicks are united first, so an overlap is not counted twice.

| | Comparison | W0, 7 encounters | W0, all 29 | W1, 7 encounters | W1, all 29 |
| --- | --- | ---: | ---: | ---: | ---: |
| Zb | After minus before, bootstrap of encounters | **13.2%** (11.8–14.8) | **8.3%** (7.2–9.6) | **80.8%** (79.0–82.5) | **99.8%** (99.5–99.9) |
| Zf | The same, sign flips of encounters | 4.2% (3.5–5.2) | 5.4% (4.5–6.5) | **65.3%** (63.2–67.4) | **99.8%** (99.5–99.9) |
| Zs | The same, sign test | 1.6% (1.1–2.2) | 3.0% (2.3–3.8) | **41.2%** (39.1–43.4) | **99.7%** (99.3–99.8) |
| Ta | Cue series turned, every shift | 5.2% (4.3–6.2) | 4.0% (3.2–4.9) | **67.0%** (65.0–69.1) | **99.8%** (99.5–99.9) |
| Tn | The same, shifts within 60 s left out | 4.8% (4.0–5.9) | 4.0% (3.2–5.0) | **66.7%** (64.6–68.7) | **99.8%** (99.5–99.9) |
| S2 | Whole record slid by 2 minutes or more | 4.8% (4.0–5.9) | 4.2% (3.5–5.2) | **66.2%** (64.0–68.2) | **99.7%** (99.3–99.9) |
| S20 | Whole record slid by 20 minutes or more | 4.8% (3.9–5.8) | 3.8% (3.0–4.7) | **67.7%** (65.6–69.7) | **99.8%** (99.6–99.9) |
| Ck | Clock wrong by 2 to 20 minutes | 5.2% (4.4–6.3) | 4.4% (3.6–5.4) | **30.6%** (28.6–32.7) | **98.1%** (97.4–98.6) |
| In | Turned inside each hunt or gap | **8.2%** (7.1–9.5) | **7.3%** (6.3–8.6) | **71.7%** (69.7–73.6) | **99.5%** (99.0–99.7) |
| Me | Matched third of the hunt, encounters | **8.2%** (7.0–9.4) | **7.8%** (6.8–9.1) | **51.2%** (49.0–53.4) | **90.0%** (88.6–91.2) |
| Mp | The same controls, cues pooled | 5.3% (4.4–6.4) | 5.6% (4.7–6.7) | **55.7%** (53.5–57.9) | **95.1%** (94.1–96.0) |
| Oh | Same point in the listener's other hunts | 5.9% (4.9–7.0) | **6.3%** (5.3–7.5) | **8.9%** (7.8–10.3) | **8.0%** (6.8–9.2) |
| Rf | A fresh stranger | 5.5% (4.6–6.6) | 5.1% (4.2–6.2) | 5.0% (4.1–6.0) | 5.3% (4.4–6.4) |

By the clock the verdicts of the click score differ from those of the buzz score in several cells. A turn inside the hunt and a matched third are too generous at both sizes (7.3% to 8.3%). For buzzes the matched third was too, and the turn inside the hunt only at 29. At size 7 the small excesses that the buzz score showed for shifts within 60 s left out, a slide of 20 minutes or more, a short clock error and the other hunts are not there for clicks (4.8% to 5.9%, all hold), and sign flips and the pooled third hold where they were too strict for buzzes. At size 29 a full turn of the record, the same with the near shifts left out, and a slide of 20 minutes or more are a little too strict (3.8% to 4.0%). A slide of 2 minutes or more holds (4.25%), and so does the pooled third.

With hunts aligned, the click score leans by 3.6 seconds. Anything that moves the cue off that place in the hunt, or that reads the lean against zero, calls it. A clock error of 2 to 20 minutes keeps the cue near its place and still calls it in 30.6% of studies of 7 encounters and in 98.1% of studies of all 29. The same fraction of the listener's other hunts is too generous as well (8.9% and 8.0%), so keeping the fraction is not enough for clicking. A fresh stranger holds. The lean is in every stranger's hunt, so a new stranger looks like the old one. That is the limit the plan named for the reference: it cannot see a pattern every stranger shares.

The strongest rival for the 99.8% is that locking hunt number to hunt number is tighter than two whales that are only deep at the same hour. A high rate here can overstate the false alarms a real study would meet. The clock world can understate them, because two tags from different dates share no hour, weather or prey.

### The end of a hunt

The cue is the end of one of the stranger's hunts. No response is planted in these cells. About 82 cues by the clock and about 90 with hunts aligned enter a study of 7 encounters, and about 341 and about 374 enter a study of all 29.

| | Comparison | W0, 7 encounters | W0, all 29 | W1, 7 encounters | W1, all 29 |
| --- | --- | ---: | ---: | ---: | ---: |
| Zb | After minus before, bootstrap of encounters | **13.4%** (12.0–15.0) | **7.5%** (6.5–8.8) | **100%** (99.8–100) | **100%** (99.8–100) |
| Zf | The same, sign flips of encounters | 2.1% (1.6–2.8) | 5.2% (4.3–6.2) | **90.5%** (89.1–91.7) | **100%** (99.8–100) |
| Zs | The same, sign test | 1.7% (1.2–2.4) | 3.0% (2.4–3.9) | **90.5%** (89.1–91.7) | **100%** (99.8–100) |
| Ta | Cue series turned, every shift | 4.2% (3.4–5.2) | 4.8% (4.0–5.9) | **99.8%** (99.5–99.9) | **100%** (99.8–100) |
| Tn | The same, shifts within 60 s left out | 4.1% (3.3–5.1) | 4.5% (3.7–5.6) | **99.8%** (99.5–99.9) | **100%** (99.8–100) |
| S2 | Whole record slid by 2 minutes or more | 4.1% (3.3–5.1) | 4.6% (3.8–5.6) | **99.8%** (99.5–99.9) | **100%** (99.8–100) |
| S20 | Whole record slid by 20 minutes or more | 4.2% (3.4–5.2) | 4.5% (3.7–5.5) | **99.8%** (99.5–99.9) | **100%** (99.8–100) |
| Ck | Clock wrong by 2 to 20 minutes | 4.6% (3.8–5.6) | 4.4% (3.6–5.4) | **99.7%** (99.3–99.8) | **100%** (99.8–100) |
| In | Turned inside each hunt or gap | 4.2% (3.4–5.2) | 4.3% (3.5–5.3) | **99.7%** (99.3–99.9) | **100%** (99.8–100) |
| Me | Matched third of the hunt, encounters | 5.8% (4.8–6.9) | 5.0% (4.1–6.0) | **98.2%** (97.5–98.7) | **100%** (99.8–100) |
| Mp | The same controls, cues pooled | 4.2% (3.4–5.2) | 4.6% (3.8–5.6) | **98.5%** (97.8–98.9) | **100%** (99.8–100) |
| Oh | Same point in the listener's other hunts | 0.0% (0.0–0.2) | 0.0% (0.0–0.2) | 1.1% (0.7–1.6) | 1.2% (0.8–1.8) |
| Rf | A fresh stranger | 4.5% (3.7–5.5) | 5.3% (4.4–6.4) | 5.1% (4.2–6.2) | 4.5% (3.7–5.5) |

Clicking at a hunt end follows this table. In W1 it is 100% except the other hunts' ends (0.2% and 0.0%) and a fresh stranger (4.8% and 5.2%). By the clock the bootstrap is too generous (13.0% and 7.5%), the other hunts' ends are 0.0%, and a fresh stranger holds.

The plan expected a hunt end in W0 to hold for every comparison except the sign test at size 7. The bootstrap is too generous, sign flips are too strict at size 7 (2.1%), the sign test is too strict at 29 encounters as well as at 7 (3.0%), and the other hunts' ends find the cue in 0 of 2,000 studies at both sizes. Those controls are themselves hunt ends. An end has an empty two minutes after it, so the control scores sit far from zero. A clock-placed cue does not. A band that asks whether the cue is as far from zero as those ends almost never says yes.

In W1 the cue sits on the listener's own hunt end. The mean buzz score is −0.63 and the mean click score is −89 seconds. The plan expected every comparison except the other hunts' ends and a fresh stranger to be too generous, and those two to hold. The first part is what printed. A fresh stranger holds. The other hunts' ends are too strict (about 1% for buzzes, at or under 0.2% for clicks), where the plan expected a hold. The observed score is the same large negative number the other comparisons use. The chance sets, which are the ends of the other hunts, rank farther from zero often enough that the observed score is the extreme one in only about 1 study in 100. The nearer-side count below gives 2.0% and 0.3%, so the count is not the reason. A likely one, which the bench did not test: under this mapping the cues are nearly all of the listener's own hunt ends, and each chance set draws again from those same ends, so the observed mean sits in the middle of sets that scatter around it.

## The same bands, counted by the nearer side

Added on 2027-01-02, after the full run, by the supervisor of that run. Exploratory: the tables above had been read. The program and its output are unchanged. [`rank.py`](../experiments/tag-onset-bench/rank.py) runs the twelve cells with nothing there again, on the same seeds and the same chance sets, and changes only how a band is counted. [Output](../experiments/tag-onset-bench/rank.txt).

The plan counts a band by distance from zero: k is the number of chance sets whose score is at least as far from zero as the observed score. That is a fair count when the chance sets are centred on zero, as they are when a whole record is turned or slid. Controls taken from a chosen part of the hunt are not centred on zero. There the plan's count asks whether the cue is farther from zero than its controls. A reader of a control usually asks whether the cue lies outside its controls, and that is the second count. With `low` the chance sets at or below the observed score and `high` those at or above it, p = min(1, 2 × (min(low, high) + 1) / 201). A tie, and a chance set with no cue left, count on both sides. This is the band with the score as one more set of [T-4217](onset-bench.md), `band_one` in `tools/onset_bench.py`. A fair band is found in 10 of 201 studies under either count. The three readings against zero use no band, so their lines are the same in both outputs, and `rank.py` stops if they are not.

Buzz starts, nothing there. Each cell gives the plan's count, then the nearer side with its 95% Wilson limits. **Bold: the lower limit of the nearer-side rate lies above 5%.**

| | Comparison | W0, 7 encounters | W0, all 29 | W1, 7 encounters | W1, all 29 |
| --- | --- | ---: | ---: | ---: | ---: |
| Ta | Cue series turned, every shift | 5.85% → **6.15%** (5.2–7.3) | 6.20% → **6.05%** (5.1–7.2) | 9.10% → **9.10%** (7.9–10.4) | 8.15% → **7.80%** (6.7–9.1) |
| Tn | The same, shifts within 60 s left out | 6.15% → **6.15%** (5.2–7.3) | 6.15% → 5.85% (4.9–7.0) | 9.55% → **9.20%** (8.0–10.5) | 8.75% → **8.15%** (7.0–9.4) |
| S2 | Whole record slid by 2 minutes or more | 5.70% → **6.25%** (5.3–7.4) | 6.30% → **6.45%** (5.5–7.6) | 9.45% → **9.40%** (8.2–10.8) | 8.00% → **8.25%** (7.1–9.5) |
| S20 | Whole record slid by 20 minutes or more | 6.05% → 5.95% (5.0–7.1) | 5.65% → **6.15%** (5.2–7.3) | 9.60% → **9.70%** (8.5–11.1) | 7.95% → **7.90%** (6.8–9.2) |
| Ck | Clock wrong by 2 to 20 minutes | 6.15% → **7.40%** (6.3–8.6) | 5.90% → **7.45%** (6.4–8.7) | 3.95% → 5.15% (4.3–6.2) | 3.35% → 4.05% (3.3–5.0) |
| In | Turned inside each hunt or gap | 5.70% → **6.00%** (5.0–7.1) | 6.10% → 5.70% (4.8–6.8) | 2.85% → **8.50%** (7.4–9.8) | 0.75% → **16.75%** (15.2–18.4) |
| Me | Matched third of the hunt, encounters | 6.30% → **13.40%** (12.0–15.0) | 6.55% → **13.50%** (12.1–15.1) | 7.25% → **14.20%** (12.7–15.8) | 6.05% → **13.05%** (11.6–14.6) |
| Mp | The same controls, cues pooled | 3.25% → **8.35%** (7.2–9.6) | 3.00% → **8.55%** (7.4–9.9) | 5.55% → **12.35%** (11.0–13.9) | 5.55% → **11.80%** (10.5–13.3) |
| Oh | Same point in the listener's other hunts | 6.35% → **9.45%** (8.2–10.8) | 7.25% → **10.65%** (9.4–12.1) | 5.60% → **7.60%** (6.5–8.8) | 5.10% → **6.75%** (5.7–7.9) |
| Rf | A fresh stranger | 5.25% → 5.45% (4.5–6.5) | 5.30% → 5.25% (4.4–6.3) | 4.15% → 4.15% (3.4–5.1) | 4.45% → 4.50% (3.7–5.5) |

**Where the whole record moves, the count does not matter.** In this table every turn and every slide is within 0.6 point of its rate under the plan's count. A fresh stranger holds under both counts in all twelve cells, for both scores (4.2% to 5.6% by the nearer side).

**Where the controls come from a part of the hunt, it does.** A matched third is called in 13.1% to 14.2% of studies, and in 8.4% to 12.4% with the cues pooled, which the plan's count calls too strict by the clock. The same point in the other hunts is called in 6.8% to 10.7%. A turn inside the hunt, with hunts aligned, goes from the lowest rate of the table to 16.8% at all 29 encounters. A clock error of 2 to 20 minutes rises to 7.4% by the clock. The bench did not separate the reasons. Two are likely. These controls have a mean score that is not zero, so the plan's count measures them against the wrong centre. And buzz cues come in runs (the median gap is 66 seconds, inside the window), while each control second is drawn on its own, so the cue mean scatters more than a control mean does.

**The click score** keeps its pattern. With hunts aligned, the moves of the whole record are called in 65% to 68% of studies of 7 encounters and in 99.7% to 99.9% of studies of all 29 under both counts. By the clock, a matched third goes from 8.15% and 7.85% to 18.05% and 18.25%, the pooled form from 5.35% and 5.60% to 13.95% and 13.85%, and a short clock error from 5.25% and 4.40% to 7.90% and 6.70%.

**Hunt ends.** By the clock, the ends of the listener's other hunts call the cue in 0 of 2,000 studies under the plan's count and in 96.8% and 100% by the nearer side. A cue placed by the clock is not a hunt end and its controls are. It is nearer zero than almost all of its controls, and it falls at or beyond their edge in 96.8% and 100% of studies. That comparison tells a hunt end from an ordinary moment, which is not a response. With hunts aligned both counts stay at 2.1% or under for both scores.

The honest cuts of the planted table were taken under the plan's count and were not run again under this one.

## Responses put in

1,000 studies in each cell. The brackets are the share found at the largest null p that still finds at most 5% of the studies with nothing there, the honest cut of [T-4217](onset-bench.md). For some cells no such p exists, because more than 5% of the null p-values already sit at the smallest p the comparison returns, and the output prints `honest=missing`. That happens only for the click score in W1, which the tables below do not show: for every comparison except the other hunts and a fresh stranger at 7 encounters, and for the same comparisons except the sign test at 29. Their rates with nothing planted run from 31% to near 100%. Those comparisons cannot be repaired by a stricter cut on these records.

Silence deletes buzz starts in the 120 seconds after the cue and leaves clicking as it was. Ending the hunt early deletes buzzes and clicking from the cue through the end of that hunt, and does nothing when the cue is outside a hunt. In W0 many buzz cues fall outside a hunt. In W1 the mapping puts them inside one, unless the image was dropped. The median gap between buzz starts on these tags is 66 seconds, so the after window often holds the next buzz and often does not. One cue in five is the size [T-429](../theories/current/heard-call.md) says a design of that page can miss. One cue in two is large, and still not every cue.

### A silence, buzz score, all 29 encounters

| | Comparison | W0, one in five | W1, one in five | W0, one in two | W1, one in two |
| --- | --- | ---: | ---: | ---: | ---: |
| Zb | Bootstrap of encounters | 94.5% (93.0) | 100% (100) | 100% (100) | 100% (100) |
| Zf | Sign flips | 93.6% (93.8) | 100% (100) | 100% (100) | 100% (100) |
| Zs | Sign test | 89.6% (93.0) | 98.8% (99.5) | 100% (100) | 100% (100) |
| Ta | Every shift | 95.0% (94.1) | 100% (100) | 100% (100) | 100% (100) |
| Tn | Shifts within 60 s left out | 95.3% (93.9) | 100% (100) | 100% (100) | 100% (100) |
| S2 | Slid by 2 minutes or more | 95.0% (93.8) | 100% (100) | 100% (100) | 100% (100) |
| S20 | Slid by 20 minutes or more | 95.7% (94.1) | 100% (100) | 100% (100) | 100% (100) |
| Ck | Clock wrong by 2 to 20 minutes | 94.6% (93.6) | 100% (100) | 100% (100) | 100% (100) |
| In | Turned inside each hunt | 95.3% (93.8) | 100% (100) | 100% (100) | 100% (100) |
| Me | Matched third, encounters | 95.5% (93.7) | 100% (100) | 100% (100) | 100% (100) |
| Mp | Matched third, cues pooled | 99.2% (99.6) | 100% (100) | 100% (100) | 100% (100) |
| Oh | Same point in other hunts | 72.2% (65.2) | 100% (100) | 99.5% (99.4) | 100% (100) |
| Rf | A fresh stranger | 95.2% (95.1) | 100% (100) | 100% (100) | 100% (100) |

### The hunt ends early, buzz score, all 29 encounters

| | Comparison | W0, one in five | W1, one in five | W0, one in two | W1, one in two |
| --- | --- | ---: | ---: | ---: | ---: |
| Zb | Bootstrap of encounters | 96.4% (94.5) | 99.9% (99.7) | 100% (100) | 100% (100) |
| Zf | Sign flips | 95.5% (95.6) | 99.8% (99.8) | 100% (100) | 100% (100) |
| Zs | Sign test | 96.5% (97.8) | 99.8% (99.9) | 100% (100) | 100% (100) |
| Ta | Every shift | 91.8% (89.6) | 99.9% (99.3) | 99.0% (98.4) | 99.9% (99.8) |
| Tn | Shifts within 60 s left out | 92.0% (89.7) | 99.8% (99.2) | 99.1% (98.7) | 100% (99.9) |
| S2 | Slid by 2 minutes or more | 92.2% (89.3) | 99.9% (99.4) | 98.7% (98.5) | 99.9% (99.9) |
| S20 | Slid by 20 minutes or more | 90.9% (89.3) | 99.9% (99.4) | 98.8% (98.0) | 100% (99.9) |
| Ck | Clock wrong by 2 to 20 minutes | 96.7% (95.5) | 99.9% (100) | 99.4% (99.2) | 100% (100) |
| In | Turned inside each hunt | 96.2% (95.9) | 99.9% (100) | 99.8% (99.5) | 100% (100) |
| Me | Matched third, encounters | 94.1% (92.1) | 99.3% (99.2) | 98.8% (98.5) | 100% (100) |
| Mp | Matched third, cues pooled | 99.2% (99.3) | 99.9% (99.9) | 100% (100) | 100% (100) |
| Oh | Same point in other hunts | 77.4% (70.6) | 98.4% (98.3) | 95.4% (92.2) | 99.9% (99.8) |
| Rf | A fresh stranger | 92.4% (91.4) | 98.8% (98.8) | 99.8% (99.8) | 100% (100) |

### Seven encounters, one cue in five, buzz score

This is the size of T-2061. The honest column is the one to read beside a bootstrap, because the bootstrap's null rate is already 14%.

| | Comparison | Silence, W0 | Silence, W1 | Hunt ends early, W0 | Hunt ends early, W1 |
| --- | --- | ---: | ---: | ---: | ---: |
| Zb | Bootstrap of encounters | 62.1% (33.9) | 78.2% (55.1) | 68.2% (43.1) | 79.7% (59.6) |
| Zf | Sign flips | 35.2% (35.2) | 53.7% (53.7) | 37.5% (37.5) | 52.3% (52.3) |
| Zs | Sign test | 22.7% (24.5) | 33.6% (33.9) | 28.5% (35.2) | 41.2% (44.6) |
| Ta | Every shift | 49.2% (44.9) | 78.7% (71.4) | 37.7% (34.3) | 60.2% (48.1) |
| Tn | Shifts within 60 s left out | 47.9% (41.7) | 78.4% (71.3) | 38.2% (32.4) | 58.2% (48.7) |
| S2 | Slid by 2 minutes or more | 48.3% (45.1) | 78.1% (68.8) | 38.1% (33.9) | 59.3% (46.3) |
| S20 | Slid by 20 minutes or more | 47.8% (44.3) | 78.4% (67.5) | 37.9% (33.6) | 58.1% (45.9) |
| Ck | Clock wrong by 2 to 20 minutes | 50.5% (45.3) | 73.3% (75.6) | 54.0% (49.4) | 73.0% (74.6) |
| In | Turned inside each hunt | 51.2% (49.5) | 69.3% (74.6) | 56.2% (54.3) | 69.3% (75.0) |
| Me | Matched third, encounters | 50.8% (45.3) | 73.0% (68.9) | 55.5% (50.2) | 70.7% (67.0) |
| Mp | Matched third, cues pooled | 57.2% (63.0) | 77.3% (76.2) | 64.5% (70.1) | 83.8% (82.9) |
| Oh | Same point in other hunts | 34.9% (28.5) | 70.8% (68.2) | 33.2% (26.4) | 49.8% (46.6) |
| Rf | A fresh stranger | 39.9% (37.8) | 68.7% (71.1) | 35.5% (33.0) | 51.2% (56.1) |

One cue in two is found more often. At 7 encounters a fresh stranger finds a silence in 85.7% of studies by the clock and in 98.9% with hunts aligned, at the honest cut (87.0% and 98.8% at p ≤ .05). An early hunt end at that share is found by a fresh stranger in 44.7% by the clock and in 67.4% with hunts aligned (46.9% and 64.1% at p ≤ .05). A long slide finds that clock-placed hunt-end plant less often than a short clock error (about 46% against 69% at the honest cut). The bench did not test why. That many clock-placed cues sit outside a hunt, where the plant changes nothing, cannot be the whole reason: with hunts aligned no cue is outside a hunt and the gap is as large (54% against 87%).

The click score under a silence stays near its rate with nothing there. A fresh stranger finds it in 3.7% to 5.3% of studies across the eight silence cells (honest cuts 3.2% to 5.3%). An early hunt end removes clicking as well as buzzes. A fresh stranger then finds the click score in 98.3% to 100% of studies (honest cuts 98.1% to 100%), including 98.3% at p ≤ .05 and 98.1% at the honest cut for 7 encounters, one cue in five, by the clock.

The plan said a silence would move buzzes and not clicks, that an early hunt end would show more with hunts aligned than by the clock, and that share 0.5 and size 29 would be found more often than share 0.2 and size 7, by any reading that holds in that world. That is what printed. It also said the sign test at size 7 can miss a moderate plant. It finds the one-in-five silence in 22.7% of studies by the clock, where a fresh stranger finds 39.9%.

## What each comparison does

The windows are fixed: the 120 seconds before the cue, `[c − 120, c)`, against the 120 seconds after, `(c, c + 120]`. The cue second itself is in neither window. A cue whose window leaves the record is dropped. The [plan](../experiments/tag-onset-bench/plan.md#the-comparisons) has every constant.

| | What the chance comparison is | Where the pages took it |
| --- | --- | --- |
| Zb | The encounter means are drawn with replacement, 1,000 times. p is twice the smaller side of zero, over 1,000. A draw of exactly zero counts on both sides. | The row "compare a gain or a correlation with zero" in [T-2805](../theories/current/chance-summary.md) |
| Zf | Each encounter mean keeps its size and takes a sign. At 12 encounters or fewer, every pattern is used, including the observed one. Above that, 999 patterns and p = (1 + k) / 1,000. | "All calls of a date flipped together" in the [stillness plan](../experiments/stillness-plan.md), with the encounter in the role of the date |
| Zs | A two-sided sign test. Exact zeros are dropped. On 7 encounters only a split of 0 and 7 reaches .05 (2/128). | The sign count of [T-1442](../theories/current/hush-then-call.md), and the same arithmetic in [T-1674](null-bench.md) |
| Ta | Every cue of a listener moves by one offset, uniform around the record, the true alignment included. | The rotation in [T-1174](../experiments/heard-coda-surfacing-plan.md) and the displaced copies in [T-1816](../experiments/listener-plan/plan.md). [T-2805](../theories/current/chance-summary.md) says that on a short exchange every shift belongs |
| Tn | The same, refusing an offset whose shorter way round to zero is under 60 s. | The 60 s floor of T-1174 |
| S2 | The same circle, refusing under 120 s. | [T-2061](../experiments/towards-buzz/plan.md), one random step of 2 minutes or more. Here the circle is the whole grid |
| S20 | The same circle, refusing under 1,200 s. | [T-1655](../theories/failed/buzz-next-move.md) and [T-1931](../theories/failed/buzz-goes-down.md), a slide of 20 minutes or more |
| Ck | Not a circle. The sign is fair and the magnitude is uniform from 120 to 1,200 seconds. Cues that leave the grid are dropped. | [T-2066](../theories/failed/buzz-after-buzz.md), clocks wrong by 2 to 20 minutes |
| In | Inside each hunt, and inside each gap, one offset, and the cues stay in that segment. The window may use the record outside the segment. | [T-1606](../theories/failed/silence-before-leaving.md), a turn inside each rest |
| Me | For each cue, a second in the same third of the same hunt or gap, at least 120 s away. The study score is the mean of encounter means. | [T-429](../theories/current/heard-call.md) matches depth. Depth is not in this bench, so the match is the third of the hunt. [T-1493](../theories/current/woken.md) matches quiet moments of the same tag |
| Mp | The same control seconds, with every cue weighted equally. | The cue-weighted form of the same match |
| Oh | The same fraction along each of the listener's other hunts. A hunt-end cue uses the ends. | [T-4430](../theories/current/norway-coda-dives.md), the proposal in [T-1229](../theories/current/companion-stop.md), and the same-elapsed-second comparison in [hunt design](../experiments/hunt-design/README.md) |
| Rf | A new stranger for each listener, from the same list the observed stranger was drawn from, which may be that stranger again. The same mapping, W0 or W1. The observed score is the 201st set. | The role of moved bouts in [T-4217](onset-bench.md): a check that the program is fair, until a response is planted |

## The records

The extract is source [S2648R](../SOURCES.md), sperm whales tagged off Norway, 2005 to 2019, CC BY 4.0, in `experiments/dc-blackfish-audit/extract/`. The program checks the SHA-256 of the two files it reads and stops on a mismatch. The census, which is also a stopping check, is 37,663 rows, 27,606 regular-click intervals, 10,057 buzzes, 44 tags, 41 of them with 50 buzzes or more, 33 start dates, 7 years, 701.53 hours, the shortest record 4.12 hours and the longest 31.84.

An encounter is a group of tags whose records overlap, or whose earliest times fall within 12 hours. That is the same partition as overlap or the same UTC start date. It gives 31 encounters. Two of them have no tag with 50 buzzes, so 29 qualify. The listener is the qualifying tag in the encounter with the most buzzes. The stranger is another qualifying tag from outside the encounter. Fifteen pairs of tags overlap in time. No study pairs two tags from one encounter. No score in this bench is a listener against a whale tagged at the same time, and none is a before-against-after of a real sonar or playback exposure.

A hunt is a run of regular-click trains and buzzes with no gap over 8 minutes, kept when the run lasts at least 10 minutes. Those constants are from T-2061. Depth is not used, because only 25 of the 44 tags have minute rows of their own and the hunt has to be defined for all 44. There are 686 hunts. 10,038 buzzes fall inside a hunt and 19 fall outside. The 19 are dropped in every world. A point of zero length can bridge a gap of 8 minutes or under, and those points are in the hunt count. They add no clicking.

The main table uses the whole record, including minutes marked as an exposure. Session marks exist for 29 ids of the minute file. 25 of them are tags of this extract, and the other four are combined ids (`sw19_248ab`, `sw19_250ab`, `sw19_253abc`, `sw19_255ab`) that the bench ignores. `Baseline` does not mean the absence of sonar (fault `norway-baseline-sonar`). The sensitivity line cuts a tag at its first minute whose session is not Baseline. 23 tags have such a cut. Two tags with minute rows are Baseline throughout (`sw10_147a`, `sw19_259a`) and stay whole, as do the 19 tags with no minute rows.

## Two sensitivities, and the check that has to fail

**Time since the record began**, instead of time of day. Buzz score only. The rotations hold at both sizes (5.0% to 5.6% at size 7, 4.6% to 5.1% at size 29). The bootstrap is still too generous (15.2% and 7.1%). The sign test is still too strict (2.1% and 3.1%). A matched third is too generous (6.2% and 6.1%). A fresh stranger holds (4.8% and 5.0%). Lining the cues up by time of day is a slightly harsher clock for the slides. It is not what makes the bootstrap too generous.

**Minutes before the first exposure mark**, size 29, buzz score. The cut also makes the study smaller: by the clock 26.6 of the 29 encounters still have a cue, and about 3,160 cues enter a study where the whole records give about 5,090. The bootstrap stays too generous (8.0% by the clock, 7.4% with hunts aligned). A fresh stranger holds (5.4% and 4.8%). By the clock, the same point in the other hunts rises to 12.2% (10.8–13.7). With hunts aligned, the moves of the whole record are 6.10% to 6.95% for the buzz score, a turn inside the hunt is 0.95%, and the other hunts are 7.65%. The click score with hunts aligned keeps its lean after the cut: the bootstrap, the sign readings and the moves of the whole record stay between 82% and 96%, a turn inside the hunt is 87.7%, a matched third is 61.6% by encounters and 87.3% with the cues pooled, the other hunts are 15.0%, and a fresh stranger is 4.4%. Cutting at the first session other than Baseline does not repair the bootstrap.

**Busy minutes.** The plan required one comparison with a known answer. The cues are 40 seconds on the listener's own record, each just after a stretch with at least 60 seconds of clicking and just before a stretch with at most 10. There is no stranger. The bootstrap on the click score calls this in 2,000 of 2,000 studies at both sizes. The lower limit is 99.8%. The buzz score at those same seconds decides nothing. It is called in 79.4% of studies of 7 encounters and in every study of all 29. The fewest such seconds on a tag is 249. The plan's note of 254 was counted before the program united the click intervals. 249 is not a stopping count. Every tag still has more than 40.

## What a reader can use

These follow the numbers above.

1. **A bootstrap of encounter means against zero is too generous on these tags.** 14.4% at 7 encounters and 7.5% at 29, for buzzes, with the cue only a time of day. Sign flips of the same means are 4.0% and 4.9%. Held to a true 5%, the bootstrap finds a silence on one buzz in five in 33.9% of studies of 7 encounters, close to the sign flips at 35.2%, and well under the 62.1% it reports at p ≤ .05.
2. **Do not read clicking after a buzz against zero, or against a moved cue, when the cue sits at the same point in the hunt as the stranger's buzz.** Those comparisons call a response in 31% to 100% of studies. The lean is 3.6 seconds. A fresh stranger does not call it.
3. **A sign test on these means is too strict.** 2.4% at 7 encounters and 2.9% at 29, for buzzes by the clock. On 7 encounters only a unanimous sign reaches .05, and a silence on one buzz in five is found in 22.7% of studies.
4. **Seven encounters miss a lot of a partial silence.** A fresh stranger finds a silence on one buzz in five in 37.8% of such studies by the clock and in 71.1% with hunts aligned. All 29 encounters find it in 95.1% and in 100%.
5. **The ends of the listener's other hunts are the wrong control for a hunt-end cue.** By the clock they find it in 0 of 2,000 studies as the plan counts and in 96.8% and 100% by the nearer side: the comparison tells a hunt end from an ordinary moment. When the cue is itself a hunt end they find it in 2.1% of studies or fewer under either count. For a buzz start with hunts aligned, that comparison holds for the buzz count as the plan counts (5.6% and 5.1%) and is too generous by the nearer side (7.6% and 6.8%). For clicking it is 8.9% and 8.0%, and 13.0% and 12.5% by the nearer side.
6. **A matched control from the same part of the hunt is not safe on these tags.** Read as most pages read a control, by the side of the controls the cue falls on, a matched third of the hunt calls a change in buzzing in 13% to 14% of studies with nothing there, and the same point in the other hunts in 7% to 11%. The plan's count hides most of that, because it measures the controls against zero.
7. **A fresh stranger is the comparison that stays near 5% in both worlds, for both scores, for hunt ends, and under both counts.** It also finds the planted responses, once the study is large enough. It will not see a pattern every stranger shares. The click lean with hunts aligned is that pattern.

## What this cannot show

- Whether any page's finding about a whale is right. No published result was rescored. A comparison that is too generous does not make that finding wrong, and one that holds does not make it right.
- A shared state looser than hunt k locked to hunt k, or tighter than the clock. [T-1930](../theories/current/strangers.md) scores dive synchrony for single-tag whales paired across dates. It is not an onset at a sound, and this page does not repeat it. [T-3587](../experiments/no-answer/) moves the partners' calls on coda tables. The open row of [T-1674](null-bench.md) is a real two-tag coda design. This is not that design.
- Sonar and playback. The main table keeps those minutes. The cut at the first session other than Baseline does not remove the bootstrap's excess, and Baseline can still hold sonar.
- Towed arrays, single click times, coda exchanges, and any window other than 120 seconds or any hunt gap other than 8 minutes.
- New encounters. Both sizes are drawn from these 29.
- That the within-hunt click lean has a single cause. The bench did not look up where in a hunt the clicking falls. The rate says the lean is there, under this mapping, and that the usual comparisons call it.

## What was recounted

Added on 2027-01-02 by the supervisor of the run.

- **The whole output, by the same program.** The committed output was written on 8 threads, because the process pool could not start where Grok ran. A second run on 18 processes gave the same 828 lines.
- **Four cells, by a second program.** [`recount.py`](../experiments/tag-onset-bench/recount.py) was written from the plan and does not import the bench. It reproduces the census exactly: 44 tags, 686 hunts, 10,038 buzzes inside a hunt and 19 outside, 701.53 hours, 31 encounters and 29 that qualify. For studies of all 29 encounters with nothing there it uses its own random draws, so its rates agree only within sampling error. [Output](../experiments/tag-onset-bench/recount.txt).

| All 29 encounters, nothing there | Bench, bootstrap | Second program, bootstrap | Bench, sign test | Second program, sign test |
| --- | ---: | ---: | ---: | ---: |
| W0, buzz score | 7.50% | 7.25% | 2.85% | 2.05% |
| W0, click score | 8.35% | 8.30% | 3.00% | 3.60% |
| W1, buzz score | 6.15% | 5.90% | 2.35% | 2.60% |
| W1, click score | 99.80% | 99.75% | 99.65% | 99.55% |

The mean click lean with hunts aligned is −3.600 seconds in the bench and −3.594 in the second program.

- **Every cell of the tables on this page** was checked against the two outputs by a script.
- **Not recounted:** any band, any study of 7 encounters, the exposure cut, the hunt-end cue and the planted responses. No person has recounted anything.

## Test your own comparison

```python
import sys; sys.path.insert(0, "tools")
from tag_onset_bench import false_alarm

def my_test(study, rng):
    for row in study.rows:          # one encounter
        row.cues                    # grid indices of the cues it was given
        row.buzz, row.click         # after-minus-before at every second
        row.mean("buzz")            # the encounter mean, or None
    return p                        # one number

print(false_alarm(my_test, world="W0", size=7, studies=200))
# {"p05": (share, low, high), "p10": (share, low, high), "entered": mean number of encounters that had a cue}
# low and high are the 95% Wilson limits of the share
```

`world="W1"` aligns the hunts. `score="click"` makes `study.means()` return the click score. `how="silence"` or `how="end"` puts a response in, and needs a `share` from 0 to 1: one without the other is refused. A test that returns something other than a number from 0 to 1, or that edits a record in place, is refused too. The built-in table does not go through this function. It uses the seeds in the plan.

## Repeat it

```sh
python3 -I tools/test_tag_onset_bench.py                                          # 42 tests, made-up numbers, no extract
python3 -I tools/tag_onset_bench.py --checks                                      # the three stopping checks
python3 -I tools/tag_onset_bench.py | diff experiments/tag-onset-bench/output.txt -   # the table
python3 -I experiments/tag-onset-bench/test_rank.py                               # 6 tests of the second count
python3 -I experiments/tag-onset-bench/rank.py | diff experiments/tag-onset-bench/rank.txt -       # the nearer side
python3 -I experiments/tag-onset-bench/recount.py | diff experiments/tag-onset-bench/recount.txt -  # the second program
```

Numpy builds the score arrays and the chance sets. The counts, the hashes, the sign test and the Wilson limits are the standard library. The interpreter that wrote the committed output had numpy. Seeds are fixed, and stdout does not depend on the number of processes. `--jobs` sets the workers. On the run that wrote the output the process pool could not start, the studies ran on 8 threads, and the table took about 42 minutes. On 18 processes the same table took under 5 minutes, and the nearer-side cells under 3. `--quick` runs 40 null studies and 20 planted studies of each cell, with 40 chance sets, and does not decide a check.

The first lines of the output are:

```
tag-onset-bench mode=full
CHECK census PASS rows=37663 rc=27606 buzz=10057 tags=44 ge50=41 dates=33 years=7 hours=701.53 hmin=4.12 hmax=31.84 pairs=15 components=31 qualifying=29 hunts=686 buzz_in=10038 buzz_out=19 busy_min=249
CHECK Rf W0 size=7 score=buzz 105/2000   5.25% Wilson  4.3555- 6.3161 holds PASS
CHECK Rf W0 size=29 score=buzz 106/2000   5.30% Wilson  4.4010- 6.3704 holds PASS
CHECK busy size=7 score=click Zb 2000/2000 100.00% Wilson 99.8083-100.0000 too-generous PASS
CHECK busy size=29 score=click Zb 2000/2000 100.00% Wilson 99.8083-100.0000 too-generous PASS
```

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../SOURCES.md), CC BY 4.0. The program reads the committed extract in `experiments/dc-blackfish-audit/extract/` and checks its SHA-256 before any row.
