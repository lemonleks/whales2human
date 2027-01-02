# Does a partner's slowing opening improve a pitch forecast?

T01 · 2026-12-31 · @SeiOkami with Codex · [#5345](https://github.com/DenisSergeevitch/whales2human/pull/5345) · [Frozen plan](plan.md)

Mean absolute pitch error was **4.734034° with recent recipient history** and **4.742068° with the slowing cue** on 31 forecasts across three reused Dominica encounter groups. The planned comparison is **inconclusive**. There were zero cases in which the recipient's pre-coda pitch was rising, its history forecast pointed up and the slowing adjustment pointed down. Three slowing calls gave opposing forecast directions, but in all three the recorded pitch was already falling before the first mark.

| Group | Linked | Scored | Slowing | Bursts | History MAE, ° | Cue MAE, ° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119 | 8 | 6 | 3 | 4 | 2.380765 | 1.504869 |
| 078 | 3 | 3 | 1 | 1 | 5.130788 | 6.130788 |
| 090/091 | 59 | 22 | 2 | 5 | 6.690548 | 6.590548 |
| Equal group mean | 70 | 31 | 6 | 10 | 4.734034 | 4.742068 |

Of the 75 links entering the final mark-quality gates, five had a shared click. Among the remaining 70, 17 lacked valid past sensor coverage and 22 lacked five comparable prior windows. All 31 issues had full target coverage. The history model used 217 prior analogs, with 103 distinct group and window combinations. Cases share analogs and sensor history. The cue improved 3 case losses, worsened 3 and tied 25. Holding pitch fixed scored 5.068251°, always shifting the history forecast down scored 4.165355°, and shifting the cue flags scored 4.379221°. These comparisons share the same outcomes and weights.

Resampling bursts with the three groups held fixed gave descriptive 95% ranges of 3.718771° to 5.954208° for history, 3.681851° to 6.026649° for the cue and −0.358035° to +0.483333° for history minus cue. The 090/091 group supplied 22 of 31 cases and one third of the final weight. Its omission gave a gain of −0.062052°. All group omissions ranged from −0.450000° to +0.487948°, and all single-burst omissions from −0.244046° to +0.487948°. The single 078 burst has one third of the full-panel weight. The signed gain was −0.338995° at the 30-second earlier control on all 31 shared cases, and −0.095999° on the same 31 cases using published pitch.

## How early was the pitch change?

With no clock stress, six excursions were confirmed before the third mark. With a ±0.25 s band, three were. With a ±0.5 s band, one was, six began after it, ten were ambiguous and fourteen had no sustained run. No scored case met the early-first criterion at any tested width. The one early-third excursion at ±0.5 s was on a **nonslowing** opening. It survived the switch to published pitch. The tenth consecutive low-pitch sample preceded the marked third click by 0.555330 s, leaving 0.055330 s under the chosen stress assumption. The low-pitch run was already present at the first searched tick. Its onset is left censored, while confirmation was before the earliest third mark under the stated ±0.5 s assumption. It cannot refute the slowing forecast, because that opening did not slow. The recordings give local marks and pitch estimates with retrospective tag calibration. The ±0.5 s band is a sensitivity setting. Direct arrivals, the true acoustic clock error and the first physical change in body attitude were unmeasured.

The two presentations of earlier motion are distinct. A negative prior pitch slope says the animal was already drifting downward before the first mark. A confirmed excursion applies the stronger requirement of ten consecutive lower pitch ticks relative to the pre-coda level. Their counts need not coincide.

### Timing opportunities after review

The short search could not confirm an early-third excursion for **any of the 29 linked slowing openings** at ±0.5 s, regardless of what B did. This also applies to all six issued slowing openings. The 10 Hz search begins at the first sample at or after `F−0.5` and needs nine further ticks, with the tenth strictly before `C−u`. Here `F` and `C` are B's first and third marks and `u` is the stated uncertainty width. The independent opportunity check counts samples using only these times. Credit @abarsegov's [timing comment on #5345](https://github.com/DenisSergeevitch/whales2human/pull/5345).

| Panel | Short search before third, 0 / ±0.25 / ±0.5 s | Short search with a prior tick before third | Long search before first | Long search before third, design only |
| --- | --- | --- | --- | --- |
| All 70 links | 52 / 46 / 2 | 49 / 42 / 0 | 70 / 70 / 70 | 70 / 70 / 70 |
| 29 slowing links | 14 / 11 / 0 | 13 / 10 / 0 | 29 / 29 / 29 | 29 / 29 / 29 |
| All 31 issues | 29 / 27 / 1 | 27 / 25 / 0 | 31 / 31 / 31 | 31 / 31 / 31 |
| Six slowing issues | 5 / 4 / 0 | 4 / 4 / 0 | 6 / 6 / 6 | 6 / 6 / 6 |

Both links that could fit the ten ticks at ±0.5 s were nonslowing. Each could only fit by starting at the first searched tick, and only one was issued. Allowing the sampling phase to vary hypothetically would make room for one slowing link, with no prior tick to distinguish the start from a left-censored run. The planned longer search starts at `F−2.5` to detect early-first runs and requires the same run to reach the short window. It has room in all linked and issued cases at all three widths. The last column asks how often those longer windows would fit ten ticks before the third mark. It is a feasibility count. No movements were rescored using the longer window for the third mark.

The lack of an early-third witness on slowing openings at ±0.5 s is forced by the short search window. The pitch forecast error comparison still uses the same 31 outcomes and its verdict remains inconclusive.

## Replay

Use Python 3.11+, NumPy, SciPy and the [pinned sources](plan.md#sources-and-fixed-pairs). From the repository root with the declared private inputs beside the worktree:

```sh
python -I -X utf8 experiments/recheck-paired-opening-pitch/score.py ../private/retag.csv ../private/S06
python -I -X utf8 experiments/recheck-paired-opening-pitch/check.py ../private/retag.csv ../private/S06
python -I -X utf8 experiments/recheck-paired-opening-pitch/timing.py ../private/retag.csv
```

The independent program rebuilds the links using exact fractions, computes pitch independently from the raw acceleration, checks every primary target, analog rank, mark-order classification and weight, and recovers the same counts and errors. Both programs accept an optional private `--cases` path. The separate [timing opportunity check](timing.py) needs only the pinned annotation table to recover the full linked panels. Add `--cases` with the private scorer output for the two issued panels, which use only issue membership from that output. The scorer records excluded candidates and issued cases there. The checker can read that file or regenerate one temporarily. Code and aggregates are shared. S19A by Assayag, Gero, Paradise and Diamant supplies the marks, S06 v2 by Jacobs et al. supplies acceleration and pressure, and the Dominica Sperm Whale Project collected the field records.
