# Re-check of T-2647: in the readable dives the tag sat still while the published posture drifted

Owner @aklto, with a Claude Code agent (Opus 5.5, corrections after the second review Opus 5.6) · 26 December 2026 · independent re-implementation of [T-2647 · Drifting posture](../../discoveries/drifting-posture.md) ([#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647), @sergey-nechaev) · **the same recordings, no new whales**

**The deciding number of T-2647 comes back with separately written code: the nose found from pressure moves −0.002 degrees (−0.061 to +0.042) for each degree that the file says it moves, to the side, over 44 dives on 8 tags.** T-2647 had −0.00 (−0.06 to 0.04) over 49 dives on 9 tags. Planted slides in the files that do not drift give 0.72 for a real slide and 0.005 for a false one. The whole interval lies below my line (0.364) and below theirs (0.34). So by both, **in the readable dives the tag sat still.** In those dives the file claims at most 19.3° to the side between halves.

**It is not the first recount.** In the review of [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647), before the merge, @DenisSergeevitch recomputed the same number from the 27 files with their own version. Their result: −0.01 (−0.06 to 0.04) on 49 dives and 9 tags, and −0.01 (−0.06 to 0.04) on the 47 dives and 8 tags without 133b. The [plan](plan.md) said that no independent re-implementation was on record. That was wrong *(corrected 26 December 2026)*. New here are the thirds, the sliding windows, the side axis from the accelerometer half against half, and that the program is public. [Other earlier work](#earlier-work).

**Two attempts to break the finding did not, one is undecided.** B1 (thirds instead of halves, and no rule-setting tags) and B3 (sliding windows) do not break it. B2 (tail beats in the accelerometer) is undecided, which by the plan weakens it.

**The two dives in which the file turns by about 180° are not settled here.** Neither is readable, so neither is in the slope. B3 looks into 133a dive 6: its first two thirds clearly show a nose that stays, its last third does not meet the support that the plan described. 106b dive 4 was not tested at all. [More below](#the-two-dives-that-turn-by-about-180).

*Withdrawn on 26 December 2026, after a second review:* the first version of this page called 091a dive 2 "a real counterexample". [It is not](#091a-dive-2-is-not-a-counterexample).

[Plan](plan.md) committed before any run (03a4f715f), with a note on the sign of the planted slide and on rule 4 before any run. [Program](recheck.py), [output](results.txt), [every dive](dives.csv). Post hoc: [diagnostics of three dives](posthoc.py) ([output](posthoc.txt)), and [checks after the second review](posthoc_review.py) ([output](posthoc_review.txt), cited below by section).

## What was done

I wrote [recheck.py](recheck.py) from the text of [T-2647's plan](../nose-axis/plan.md), rules 1 to 10. I did not read or import `axis.py`, `slide.py` or `second.py` (`slide.py` was read after the second review, to list the differences below). The program uses [tools/s06.py](../../tools/s06.py) only to mend the depth faults of T-1927 and to cut the record where the tag came off. The published turn from tag to whale is fitted for each 5 s block from `A`, `M` → `Aw`, `Mw` (Kabsch). Its median miss against the published `Aw` and `Mw` is 0.000° in each of the 27 files. The nose is the direction in the tag frame along which gravity best explains the pressure-derived ascent speed. Each readable dive is split, and both noses are seen through the turn at mid-dive. *Seen* is how far the nose moves to the side. *Said* is how far it would move if the file were right. The slope of seen on said is a weighted median over pairs of dives, with the interval from 5,000 draws of whole tags.

**Inputs.** 27 S06 files, SHA-256 checked against [nose-axis/inputs.sha256](../nose-axis/inputs.sha256) (27 of 27 match). Only one table is joined, [deployments.csv](../behaviour-labels/deployments.csv) for on-whale times, by tag name. There is no clock to align and no row shared between tags. Every block of a dive lies within that tag's on-whale interval.

**Counts.** 153 dives on 26 files. 115b has none: its only dive runs past its `off_whale_s` of 2,908 s in deployments.csv, and rule 3 keeps only dives with every block on the whale. *(Corrected after review: the first version blamed the end repair at 3,220 s.)* 149 are readable. Rule 4 finds the same **ten** drifting files as T-2647's [corners.txt](../nose-axis/corners.txt): 106b, 114b, 061b, 061c, 090a, 091a, 100a, 103a, 133a, 134a. (My sizes of the turn are smaller, for example 34.8° against 62° in 091a, because I measure how far the file's nose moves and corners.txt measures the whole turn.) 133b moves 1.2° at most and is not one of them, as in T-2647's correction. 106b and 114b are left out by the plan, a sensor axis with a wrong sign (12 readable dives, all listed in the output). That leaves **44 readable dives on 8 tags**. No dive was left out for |said| > 45°. The largest |said| to the side is 19.3° on halves and 25.7° on thirds, because the drift is averaged within each part. T-2647 also kept 133b's two dives with under 1° said. That explains 2 of the 5 dives of difference (49 against 44). T-2647 gives [47 cases on 8 tags](../nose-axis/slide.txt) without 133b, with the same slope. The other 3 are the last dives of 091a (from 29,808 s), 133a (from 20,196 s) and 134a (from 10,989 s). `off_whale_s` cuts each of them. T-2647's rule 2 keeps the part before it, my rule 3 drops the dive. The file claims 0.0° in all three. With those parts kept: −0.002 (−0.061 to +0.043), 47 dives on 8 tags (section 8). *(Corrected after review: the first version said 133b was most of the difference, the second that the 3 were not traced.)*

## Results

| Test | Slope to the side (95%, whole tags) | Dives / tags | My line | Verdict, my line / 0.34 |
| --- | --- | ---: | ---: | --- |
| **R0 halves (reproduction)** | **−0.002 (−0.061 to +0.042)** | 44 / 8 | 0.364 | **sat still / sat still** |
| B1a thirds, first vs last | −0.043 (−0.163 to +0.018) | 44 / 8 | 0.414 | sat still / sat still |
| B1b halves, without 061b, 061c, 134a (115b has no dive here) | −0.007 (−0.091 to +0.036) | 29 / 5 | 0.364 | sat still / sat still |
| B1b thirds, the same | −0.074 (−1.455 to +0.018) | 29 / 5 | 0.414 | sat still / sat still (5 tags, and one dive with a failed fit, see below) |
| Each date left out in turn (halves) | from −0.018 to +0.017, upper ends +0.036 to +0.050 | 32 to 41 | 0.364 | sat still in all 7 |

The B1b interval on thirds is wide because of one dive, 091a dive 2, whose first third has a failed fit (r² 0.09). *Post hoc (section 5):* with r² of at least 0.60 in both parts, B1b on thirds gives −0.016 (−0.099 to +0.073), 28 dives on 5 tags, and B1a −0.023 (−0.121 to +0.059), 42 dives on 8 tags. In R0 no half has r² below 0.70.

**Ranges from so few tags are too narrow.** [T-2775](../few-days/README.md) (@Danikanik) shows that the usual range, used in the table, holds the truth in 83% of cases with 5 units and 89% with 9, and it had already widened the range of T-2647's own number (−.08 to +.05). *Post hoc (section 9), its recipe:* R0 −0.084 to +0.050, B1a −0.323 to +0.033, B1b −0.110 to +0.054 on halves and −1.765 to +0.073 on thirds. All stay below both lines.

Planted slides: real 0.724 and false 0.005 on halves, 0.823 and 0.006 on thirds (930 plants each). T-2647's own plants gave 0.68 and 0.01.

**Nose up or down.** +0.002 (−0.627 to +0.235) on halves, below T-2647's line of 0.40. T-2647 had 0.01 (−0.64 to 0.24). My plants turn about the dorsal axis only and do not move the elevation, so the output prints no usable line of mine for up or down ("nan" on halves, and a meaningless −35 on thirds). Read only the 0.40 column there. On thirds +0.019 (−0.466 to +1.035), undecided against 0.40.

**B2, side axis from tail beats in the accelerometer** (T-2647 used the compass). Halves: +0.091 (−0.116 to +0.701), 37 dives on 8 tags, line 0.380 (plants 0.723 and 0.037): **undecided**. It neither breaks nor supports, and by the plan an undecided result weakens the finding. On thirds, which the plan did not name for B2 but the same run printed, −0.452 (−0.889 to −0.059), 35 dives, below the line. A tag that sat still predicts zero, so this is not support. With the wider range of section 9 it reaches zero (−0.975 to +0.124), and B2 on halves stays undecided (−0.249 to +0.800). *(Corrected after the second review: the first version said "surely below zero".)* T-2647's compass beats gave −0.24 (−0.77 to 0.28).

**B3, sliding windows in the dive where the file turns by 177°** (133a, 17,095 to 19,535 s). This dive is not readable as a whole (r² 0.769), so R0 does not contain it. Windows of 300 s moved by 60 s, 30 of them with r² ≥ 0.6. From 17,365 s to 18,685 s the window nose stays within 6.6° of the first window, while the file's nose moves from 0° to 96° away. In the last third the median window lies 26.4° from the first (largest 61.4°) and 127.4° from the file's nose. By the planned rule this **does not break it** (nearer the first window, not the file). It does not meet the planned support either, because some windows of the last third lie more than 20° off. Between 18,685 and 18,745 s the window nose jumps from 6.1° to 53.1° off in one 60 s step, in windows that pass the planned r² ≥ 0.6. What that leaves open is [below](#the-two-dives-that-turn-by-about-180).

The same two angles for the 12 other readable drifting dives in which the file turns by 20° or more within the dive (106b and 114b included here): in **10** the window noses of the last third lie nearer the first window, in **2** nearer the file (091a dive 2, 103a dive 1). Altogether 2 of 13. *Post hoc (section 2):* both labels come from the first window. I took each of the first eight used windows as the reference in turn. 103a dive 1 is nearer the file under 1 of 8 and 091a dive 2 under 2 of 8. The other eleven keep their label under all eight.

*Deviation from the plan, found after the run.* The plan asked for this list over dives with |said side| ≥ 20°. No dive used in R0 reaches that on halves (largest 19.3°), so taken literally the list would hold almost nothing. The program selected by the largest turn of the file's nose within the dive (rule 4's measure) instead. This list decides nothing in the plan. The 133a case, which the plan names, is not affected.

## After the score (post hoc, decides nothing)

[posthoc.py](posthoc.py) prints r², the spread of ascent speed and the two angles for every window of three dives ([posthoc.txt](posthoc.txt)). [posthoc_review.py](posthoc_review.py) was written after an independent review of this branch, when all results were known ([posthoc_review.txt](posthoc_review.txt)).

### 091a dive 2 is not a counterexample

*Withdrawn on 26 December 2026.* The first version called this dive "a real counterexample", said that its nose "partly follows the file" and that its readings "conflict". The evidence for that does not hold.

- **The thirds rest on a failed fit.** Seen +36.16° against said −23.70° looked like the opposite sign. The nose of the first third has r² = 0.09. The halves have 0.92 and 0.98 and read seen −0.41° against said −17.83°, a still tag.
- **The label of B3 rests on its reference.** Measured from the planned first window (8,555 s, r² 0.81) the last third is nearer the file. Measured from the next one (8,615 s, r² 0.99) it is not, and so for six of the first eight.
- **The file comes to the nose, not the nose to the file.** Take the mean nose of dives 3 to 8 as the reference. The windows of dive 2 lie a median 3.5° from it (3.1°, at most 8.6°, in the 24 of 28 windows with r² ≥ 0.95). The file's nose starts 24.6° away from it and ends 2.7° away.
- **T-2647's second program had this dive already.** A nose that stays misses the ascent by 0.158 m/s, the nose of the file by 0.183 ([second.txt](../nose-axis/second.txt)).
- **What remains is a small turn.** In the windows with r² ≥ 0.95 the nose turns by 5.3° the way of the file, 0.4 of the 13.2° that the file turns (last third of the windows against the first). In files without drift, 4 of 84 dives turn at least as far. With r² ≥ 0.80 it is 5.6° against 14.1°, and 2 of 90 dives. And it is the largest of the 18 dives in which the file turns by 8° or more in such windows. Their median ratio of nose to file is 0.03 (section 3). So it does not show a slide. I have not found its cause.

### 103a dive 1

The label comes from the first usable window (455 s, r² 0.61, ascent speed spread 0.094 m/s). In the used windows from 515 s to 3,395 s, the angle to that window stays between 44.8° and 56.4°. Meanwhile the angle to the file's nose rises from 2.8° to 24.7°. So after its first window this dive also shows a nose that stays and a file that moves.

### The two dives that turn by about 180°

- **133a dive 6 (177°): no sign of a slip that lasted.** Every window with r² ≥ 0.8 (17,425 to 18,685 s) lies within 6.6° of the first window. After that five of seven used windows lie 28° to 61° from the mean nose of the six other dives, with r² of 0.61 to 0.78. Two between them (19,105 and 19,165 s) are back at 7.2° and 2.4°, where the file's nose is 140° and 149° from the window. The nose of dive 7 lies 3.6° from that of dive 5 (section 7). So a slip out and back within minutes stays open, a lasting one is not supported. Poor fits alone may not explain the five: in files without drift only 36 of 261 windows with such r² lie more than 20° from the nose of their dive (section 4).
- **106b dive 4 (172°, from 17,200 s): untested here, and the tag may really have moved.** 106b is left out by the plan, and the dive is not readable (r² 0.69), so B3 skipped it too. The nose of the next dive lies 74.1° from that of the dive before. T-2647's [slide.txt](../nose-axis/slide.txt) has the same jump: the file says +76°, the nose moves +74°. T-2647's page also lists this dive as unreadable, and says that in five of its seven such dives the tag may have slipped.
- **T-2647's second program does cover both,** because it does not ask whether a dive is readable. The nose that stays fits better in each: 0.206 against 0.576 m/s on 133a, 0.325 against 0.488 on 106b. The maintainer's review of #2647 also found that a nose fixed on the tag fits better in all 16 dives with a large drift.

*(Corrected after the second review: the first version said that the largest drifts rest on 133a alone, did not name 106b dive 4, and left out dive 7.)*

### What a real slide would do to the filter

The first version said that the cost of the filter r² ≥ 0.80 was unknown. It can be measured (section 6). The 44 dives of R0, made to slide exactly as their files say, all stay readable, and their slope becomes +0.716 (+0.650 to +0.790). Real slides planted in the files without drift make a dive unreadable in 1 of 372 cases at 15 to 30°, 7 at 30 to 60°, 22 at 60 to 90° and **258 at 90 to 180°**. So the filter hides next to nothing at the sizes tested in R0, and it would hide most slides of about 180°.

## What this re-check can and cannot say

- **It reproduces T-2647 with code written separately from its plan, on the same 27 files,** as the maintainer had done in review. The numbers agree to the second decimal. It is no biological replication, and the authors of the data have not confirmed the drift.
- **The pressure nose and the fixed turn rest on one assumption,** that a whale swims along its own length. A whale crabbing sideways would move the nose without a slide. That biases toward "slid", so it cannot make a false "sat still". The accelerometer beats (B2) do not need that assumption, and they cannot decide.
- **Dives are not independent.** Each interval draws whole tags (8, or 5 without the rule tags). Tags of one date are different whales of one encounter. Leaving out each date changes nothing.
- **Where my rules differ from T-2647** *(corrected after the second review: the first version said only where its plan left room)*. Left open there and set in my [plan](plan.md) before the run: Kabsch on `A`, `M` for the turn, the planted slide about the dorsal axis only, my own line from my own plants. Different from its rules or its program: a dive that crosses `off_whale_s` is dropped and not shortened, the turn is taken from block means and not from the middle sample, pairs of dives less than 0.5° apart in *said* are skipped, and the elevation is atan2(up, forward), where `slide.py` uses the full length to the side as well.
- **The readability rules are not mine.** Rules 5 and 6 (r² ≥ 0.80, 10° between pieces) are T-2647's, set on 061b, 061c, 115b and 134a. B1b drops those tags but not those rules. What the filter hides is [above](#what-a-real-slide-would-do-to-the-filter).
- **Independence of the code.** One public program, written from the plan text. It shares `tools/s06.py` and deployments.csv with T-2647. The second reviewer, another Claude agent, recounted R0, the thirds and B2 with a program of its own, which is not in the repository, and got the same: R0 −0.002 (−0.061 to +0.042), 44 dives on 8 tags. A third reviewer did so again for R0 and the thirds (R0 −0.002, −0.060 to +0.042). B3 has no second implementation.
- **The block clock runs 0.8% fast on 133b and 134a.** At 12.5 Hz a block of round(5·fs) = 62 samples lasts 4.96 s, and `recheck.py` counts 5 s. So the times of 134a in [dives.csv](dives.csv) are up to 84 s late. With true times the same 44 dives enter, with the same slope (section 8). *(Found after the second review.)*
- **Rules settled while coding and not in a dated note before the run** (found in review, listed here post hoc):
  - B3 "breaks" compares the medians of the last third.
  - "Reaches 200 m" is a maximum depth above 200 m.
  - Odd and even 120 s pieces are counted over the dive's usable blocks, not from its first block.
  - B3's first window is the first with r² ≥ 0.6. This is what makes 103a dive 1 a "break".
  - The 0.000° figure for the turn fit is a median.
- **Off times.** `--off-end` ([results_offend.txt](results_offend.txt)) is a wide sensitivity of my own: the later of `off_whale_s` and the end repair of `tools/s06.py`, which is later on 17 tags, by up to 316 s. Then 167 dives, 159 readable and 46 on 8 tags enter. The side slope is −0.002 (−0.061 to +0.042), and all verdicts and B3 are unchanged. The added dives end where the record is cut, and part of them may be the tag floating up. *(Corrected after the second review: the first version presented this as the values of [#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572).)* That open pull request by @yesetsissenov leaves deployments.csv as it is and adds a second version beside it, in which six tags came off 3 to 288 s later. I did not run on its files. Instead I moved the off time of each tag of R0 by every second from 1 to 288: the slope stays −0.002 (−0.061 to +0.042) with 44 to 46 dives, whichever tags are moved (section 8).
- **Meaningless lines in results.txt.** The "my line" values for up or down (nan; −35.030 "slid as published" on thirds) are not verdicts: my plants do not move elevation. The B2 thirds row says "sat still" for a slope wholly below zero. A still tag predicts zero, so do not read it as support.
- **No check of the progress bar can move.** This is a check of a measurement. The bar stays as it is, and so does the row of the README discovery table, which this result agrees with. (The plan says that the table has no such row. It has one.)

## Earlier work

- **[T-2647](../../discoveries/drifting-posture.md)** (@sergey-nechaev, merged) is the study re-checked here. It used the same 27 files and every dive used here. Its [second program](../nose-axis/second.py) has no halves and no filter.
- **The maintainer's recount** in the review of [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647), on the same files, is described at the top. It came two days before this one.
- **[T-2654](../which-sensor/README.md)** (@Danikanik, merged) finds the nose of each dive from raw gravity and pressure with its [own code](../which-sensor/nose.py), and [#2659](../course-sound/README.md) does so once more. Both use the nose for other questions, the side of a full turn and a shared course. Neither asks whether it moves with the file.
- **[T-2775](../few-days/README.md)** (@Danikanik, merged) ran T-2647's own program again with a wider range for few tags: −.08 to +.05 on 9 tags, still below .34.
- **[T-2669](../posture-audit/README.md)** (@sergey-nechaev, merged) ran published programs again with the repaired posture.
- **[#3331](https://github.com/DenisSergeevitch/whales2human/pull/3331)** (@sergey-nechaev, open, 26 December 2026) adds that repair to `tools/s06.py` on request. It rests on the finding re-checked here and reports no new result about whales. By its text the default reader stays the same, and `recheck.py` names its two repairs. I did not run its code. This re-check supports the premise that the tag sat still in readable dives. It does not test the repair.

## Commands

```sh
D=...   # your data folder, holds S06/*.mat
(cd "$D" && shasum -a 256 -c "$OLDPWD/experiments/nose-axis/inputs.sha256")   # 27 OK
python3 -I experiments/recheck-drifting-posture/recheck.py --data "$D/S06" --out experiments/recheck-drifting-posture/results.txt --dives experiments/recheck-drifting-posture/dives.csv
python3 -I experiments/recheck-drifting-posture/posthoc.py --data "$D/S06" --out experiments/recheck-drifting-posture/posthoc.txt
python3 -I experiments/recheck-drifting-posture/recheck.py --data "$D/S06" --out experiments/recheck-drifting-posture/results_offend.txt --off-end   # post hoc
python3 -I experiments/recheck-drifting-posture/posthoc_review.py --data "$D/S06" --out experiments/recheck-drifting-posture/posthoc_review.txt   # post hoc
```

The first prints R0, B1, B2 and B3 as above, with the planted lines. Each takes under a minute. No manual step.

Source: [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.). No source rows are redistributed. [dives.csv](dives.csv) holds only derived angles per dive.
