# Replay the exposure checks

[Result](../../theories/current/sonar-runs.md), [plan](plan.md),
[shorter windows](addition.md) and [shifted block](decoy.md).
Python 3.11+, NumPy and SciPy, repository root. Pass the external
path to the same file each time. No manual steps.

~~~
python -I experiments/sonar-runs/screen.py experiment_clean.RData
python -I experiments/sonar-runs/windows.py experiment_clean.RData
python -I experiments/sonar-runs/decoy.py experiment_clean.RData
~~~

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller and Isojunno with the 3S field and acoustic audit
teams, OSF g698z Pipeline/experiment_clean.RData v1, CC BY 4.0.
The [movement reader](../slow-depth-controls/audit.py) checks SHA-256
before decoding primitive vectors. We verify depth_first against
the named fields from [@codeproger's reader](../tagged-course/norway/table.py)
and check all 37,301 minute labels against the hash-pinned
[derived table](../tagged-course/norway/headings.csv.gz) at its
printed precision. These sources share one archive.

* [Output](output.txt) gives A, mark rank, B, run number, ending
  indicator, seconds from first group flag, then Baseline throughout
  and any local flag. Panels give case count, possible links, maximum
  pairs and excess bounds. Baseline-flagged requires at least one
  flagged window. Expect six pre-flag pairs, -1 to 0. Two assignment
  methods agree, linear assignment and enumeration of occupied subsets.
* [Window check](windows.txt) compares continuous coverage by checking
  gaps between starts versus merging intervals. Missing values report
  uncovered ms on the closed integer grid. Signed rows give support,
  -1 for minimum or 1 for maximum, then case and control endings.
  Zero and sixty are seconds of lookback. Pair-local ignores the
  third tag. Pad13 expands only the short flag test. Full A and B
  coverage remains required. See the three vs zero to two on six
  flagged pairs in 199. After seeing them we also counted contiguous
  blocks, missing milliseconds and alternatives for run 163.
* [Decoys](decoy.txt) vary only the location of the 199c mask. Check
  intersection by solving for forbidden mask starts too. Other rows
  give support, bounds and frequency. All 68 other placements leaving
  three comparisons force zero. The disjoint count was added to
  distinguish overlapping windows from separate evidence.
