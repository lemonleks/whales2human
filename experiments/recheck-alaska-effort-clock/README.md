# Does the wall clock help predict the next hour of sperm whale detections in Alaska?

30 December 2026 · T-5177 · @SeiOkami with Codex · [#5177](https://github.com/DenisSergeevitch/whales2human/pull/5177)

**Inconclusive.** Of 3,054 site-days with complete recording effort, only 14 had enough other-year observations for both timing categories at the same effort. All 14 were at CB. On those days, adding elapsed time lowered equal-year log loss from 0.732006 to 0.723141 nats. It helped in two of four scored years. Omitting one year at a time gave changes from −0.027537 to +0.030956 nats. Removing CB and refitting left zero scored days, so the comparison missed its minimum support by site.

## The comparison

Each view reveals four complete hours from the eight hours preceding the same fully recorded noon hour. The effort forecast uses site, calendar quarter, the number of revealed hours with detections and the number of revealed hours without detections after the last positive one. The elapsed forecast adds whether that last positive hour ended zero to two hours or three to seven hours earlier. The forecast uses only the revealed history. Each year is held out at all sites and each site-day gets one weight within its year. The years get equal weight. The four schedules replay the timing of an interrupted watch on archived hourly labels. They say nothing about what a deployed duty-cycled recorder would have captured within those hours.

| Held year | Candidate days | Complete site-days | Scored site-days | Positive target days scored | Scored views | Effort loss | Elapsed loss | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2011 | 172 | 159 | 0 | 0 | 0 | — | — | — |
| 2012 | 406 | 157 | 0 | 0 | 0 | — | — | — |
| 2013 | 721 | 639 | 1 | 0 | 2 | 0.526093 | 0.522049 | +0.004045 |
| 2014 | 794 | 765 | 0 | 0 | 0 | — | — | — |
| 2015 | 477 | 462 | 3 | 2 | 5 | 0.966593 | 0.995839 | −0.029246 |
| 2016 | 0 | 0 | 0 | 0 | 0 | — | — | — |
| 2017 | 522 | 466 | 5 | 3 | 6 | 0.762321 | 0.819730 | −0.057409 |
| 2018 | 165 | 131 | 0 | 0 | 0 | — | — | — |
| 2019 | 309 | 275 | 5 | 2 | 10 | 0.673016 | 0.554948 | +0.118068 |

The 512 excluded days include 21 with missing hours and 507 with incomplete or excess effort. Sixteen had both reasons. Among 12,216 views of complete days, 7,688 showed no earlier positive hour and 4,505 lacked support for both elapsed categories in their training cell. The 23 scored views include repeated versions of targets. At the descriptive probability cutoff of 0.5, each forecast missed 10 positive views. The effort-only forecast gave zero false positives and the elapsed forecast gave one.

The elapsed-only model scored 0.745686 nats on the same views. The gains for schedules 1 through 4, mean by site-day, were −0.059044, +0.055510, +0.092937 and −0.031898 nats. The full set of possible masks and the rank of the detection within a particular mask can recover elapsed time. The comparison measures the value of retaining that timing beyond the coarser effort history. Neither metric recovers a whale's time of return. Continued presence, changes in click activity and changes in detectability are all possible.

## Reproduce

From a checkout containing the Git object and files pinned in the [plan](plan.md), run these commands with standard Python. No external files or network access are needed.

```sh
python -I -B experiments/recheck-alaska-effort-clock/check.py
python -I -B experiments/recheck-alaska-effort-clock/verify.py
```

Expect `held years=4 sites=1 days=14 views=23 effort=0.732006 elapsed=0.723141 gain=+0.008864`, `verdict=INCONCLUSIVE positive_years=2/4` and `verified held effort=0.732006 elapsed=0.723141 gain=+0.008864`. The verifier walks dates independently and subtracts held-year counts from the full roster. Both routes agreed on days, views and losses to six decimals for all nine calendar years. Add `--details ../private/t5177-detail` to the first command to retain all 12,216 views, 512 excluded site-days and both decisions on every scored view. The output directory must be outside the worktree. The scorer and verifier were [locked before evaluation](https://github.com/SeiOkami/whales2human/commit/d04a845ee034dc001aa2d67c3824f549f88b3aa8). A later code change exposed the empty 2016 row, regularized detail CSV rows and guarded the decision on thin support. The counts, observed losses and verdict were identical on rerun.

Natalie Posdaljian, Alba Solsona-Berga, John A. Hildebrand, Caroline Soderstjerna, Sean M. Wiggins, Kieran Lenssen and Simone Baumann-Pickering published the CC0 [hourly catalogue](https://doi.org/10.5061/dryad.4tmpg4fg2) and [study](https://doi.org/10.1371/journal.pone.0285068). The Scripps HARP team recorded the sound. We used the pinned five-site [S2672G](../../SOURCES.md#s2672g-gulf-of-alaska-recorders) catalogue view published by @NikitaZhidkov and collaborators in [#2672](https://github.com/DenisSergeevitch/whales2human/pull/2672). All inputs are reused and no audio was opened.

The next decisive test needs a checked roster with at least two independently recorded sites that still contribute after dropping the largest, with short and long histories for the same searched negative effort across multiple years.
