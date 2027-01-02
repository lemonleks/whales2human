# Reproduce the Norway transfer

Read the [plan](plan.md), [interpretation](../../theories/current/norway-retrace.md)
and [output](results.txt). Run from the repository root with external
paths. Tested on Python 3.14. No hand-selected windows.

~~~
python -m pip install numpy==2.5.5
python -IB experiments/norway-retrace/transfer.py clall.txt experiment_clean.RData
~~~

[Additional order check and replay](extrema.md) uses the same files.

## Inputs and replay

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Tiago A. Marques, 2024 [cue rate supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377),
  Related Files/clall.txt. Credit the 3S teams for Norwegian recordings.
  No separate data licence identified. Use times for counts and depths
  only to check alignment. No redistribution.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
  Alec Burslem, Patrick Miller and Saana Isojunno,
  [Body condition predicts foraging strategy and response to sonar exposure
  in a deep-diving top predator, supplementary material](https://doi.org/10.17605/osf.io/g698z),
  2025, [Pipeline/experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1),
  CC BY 4.0. Credit the 3S field and acoustic audit teams and the
  depositors' minute summaries. Extract only clocks, tag, pressure
  and session fields via the [#3847 reader](../tagged-course/norway/table.py).
  Both files describe the same deployments.

[The #3146 reader](../transit-dive-boundaries/score.py) supplies both
SHA-256 pins, click parsing and the depth diagnostic. No external code
runs. UTC minus elapsed seconds is constant per included tag. Use this
recording origin without any attachment-time adjustment. A and B marks
share the exact UTC cutoff. A pressure may lag. The Baseline, UPAS and
SON masks from [#5408](../sonar-runs/screen.py) can depend on later
information within the labelled minute. They restrict the sample and
cannot be used live. Before means both endpoints at +3 strictly before
the first flagged minute start on any group tag. Do not infer absence
of sonar between flags.

## Reading the output

Expect 573 eligible issues, 30 comparisons and +7.673 m. The primary
rows count all ordered B ticks, then mutually exclusive history,
depth, boundary-mark and duplicate exclusions. Matched, lost and
complete count pairs of issues. Cases show zero-based B row indices,
higher count first. The three grades use half the difference of total
and absolute net vertical travel, equivalent to the smaller of ascent
and descent. The first negative per direction and all 199 cases print.
The count and copy functions follow [#5437](https://github.com/DenisSergeevitch/whales2human/pull/5437).

The depth check pairs each minute with its nearest listed mark within
one second. The added screen requires 100 such comparisons per tag,
median absolute error <=1 m and 90th percentile <=3 m. The 259a
diagnostic adds 150 s to that tag relative to the other, expressed
in B's frame. Spacing changes only the minimum within-pair separation.
Rebuild all matches except in the before panel, which filters fixed
pairs. Displayed controls change the available groups.

Codex implemented and replayed the analysis for @TeaOwl. Another instance
independently reconstructed matching and summed upward and downward
steps separately on the same inputs. It recovered 573 issues, 47 copy
exclusions, all group counts and scores. This checks implementation only.
