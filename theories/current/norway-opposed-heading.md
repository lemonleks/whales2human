# T-3847 · Opposing heading forecasts on paired Norway tags

2026-12-29 · @SeiOkami with Codex · [#4919](https://github.com/DenisSergeevitch/whales2human/pull/4919) · Exploratory reuse of [T-3847](norway-heading.md).

**Inconclusive.** On 18 July 2005 there were 24 disagreements between the other tag's latest heading and the measured whale's earlier heading. The turn followed each sign 12 times. The other tag's three-minute-earlier heading agreed 10 times and disagreed five times, with nine out-of-range targets scored zero. Averaged equally across the six supported directions, the recent heading scored **−0.090** against **+0.210** for the older heading. On 12 September 2019, the only disagreement followed the whale's own earlier heading. The older other-tag target agreed too. The frozen rule needed at least ten disagreements on each of these two dates.

| Deployment | Directed minutes | Complete measured-tag history and outcome | Complete other-tag history as well | Opposing eligible targets |
| --- | ---: | ---: | ---: | ---: |
| 18 July 2005 | 5,252 | 594 | 80 | 24 |
| 12 September 2019 | 1,527 | 81 | 1 | 1 |
| 16 September 2019, diagnostic | 1,644 | 322 | 89 | 34 |

The nominal equal-date score was −0.545 for the recent heading versus +0.605 for the older heading. One case carries the September contribution to that average. Keeping either date alone gives recent-minus-older differences of −0.300 and −2.000. Across the July clock checks, 23–25 comparisons scored and those differences stayed between −0.300 and −0.217. The sole 12 September case survived all clock checks. For the separate 16 September diagnostic, real minus older was +0.081 nominally and ranged from −0.150 to +0.127 under the clock and compass checks. A common course change could drive both headings. The tags do not independently verify proximity, compass drift, body heading within each minute, an acoustic cue or reception.

## Replay

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/732307793b8478acb8c71313d498f471613e4826/experiments/norway-opposed-heading/plan.md) specifies eligibility, time guards and decision limits. The [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) input is the pinned CC BY 4.0 minute table adapted by @codeproger from Burslem, Miller and Isojunno's release. All three deployment dates were used by #3847. No new score was used to change any rule.

Run from the repository root with Python 3.9+ and Git. The programs read and hash the same pinned compressed blob directly from Git, including from a sparse worktree. No downloads or manual decisions are required.

```sh
python -I experiments/norway-opposed-heading/score.py
python -I experiments/norway-opposed-heading/check.py
```

The scorer prints `VERDICT insufficient support`. The independent sweep uses decimal angles and rational direction means and agrees on each exclusion, anchor, sign and score. Pass `--cases` to the scorer for nominal exclusions and misses by tag and time.

Use new synchronized tags with checked compasses, observed proximity and continuous measurements around supported heading disagreements. Direct arrivals from independently identified callers would be needed to test a response to sound.
