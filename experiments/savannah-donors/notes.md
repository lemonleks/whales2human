# Notes before the score

## 30 December 2026, after the plan commit and before any crossed pair was planted

- The inputs match [inputs.sha256](inputs.sha256) and the archive listing of 627 files. `gate.pick` rebuilt the same 126 hosts and 20 donors in the same order. These 20 are every donor the recorder offers under T-3944's rules: 14 in odd weeks and 6 in even weeks, so none was left unused.
- 1,884 of 2,520 pairs are kept. 194 share a day and 442 point within 20 degrees of a busy direction. All 126 hosts have donors of both halves and all 20 donors have hosts of both halves, so the study does not abstain.
- To try the scorer I ran it on made-up crossed outcomes. That run also printed the line on the original 126 pairs: 89.6% with each donor once, and the six leave-outs, of which only the one already given in the plan (48 of 68) is below 80%. The scorer had been written before that run, and no rule or program was changed because of it.
- Details settled while coding: the share of variance and the spread of rates use the population form; the middle and the 95% span of the redraws use NumPy's `median` and `percentile`; the rebuild copies the `loudest` column from the published table, which the search does not use.
