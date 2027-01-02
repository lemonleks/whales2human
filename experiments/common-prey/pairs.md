# Selecting just one pair per deployment can reverse the gain

T-5551 · [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Retrospective plan](pairs-plan.md) · [All scores](pairs.txt)

**The improvement depends on which two tags enter.** Restricting
each deployment to one unordered pair gives positive gains in five
of nine panels without depth and seven with depth. Removing 2005
gives negative gains in all three remaining panels for both models.
These panels share observations and cannot be counted as independent
replications.

## One partner for each B minute

In the [field replay](field.md), 11,082 directed forecasts used
8,001 distinct target minutes. Two deployment blocks had three tags
each. In those blocks two potential partners could share the outcome
for a single tag B. Here each block supplies one pair and we retain
both directions. The three possible pairs from 2005 day 199 crossed
with three from 2019 days 254/255 give nine panels. The other five
blocks always contribute the same pairs. Every full panel contains
14 directions, 6,207 to 6,691 forecasts and **zero repeated B minutes**.
Overlapping histories and simultaneous observations still matter.

As before, we add A's current buzz flag to B's two-flag history
for B's next-minute forecast. Lower Brier loss is better. Gain is
unsplit loss minus split loss, with directions then blocks equally
weighted. Each training set excludes the entire scored deployment.
The second reading includes starting depths within 100 m as a
binary predictor in both fits.

* Without depth, gain ranges from −0.000301 to +0.000586. For
  example, keep 199a with 199b. Selecting 254a with 255b gives
  −0.000108, while 254a with 255c gives +0.000586.
* With depth, gain ranges from −0.000266 to +0.001274. Both losses
  against the unsplit forecast occur with 199b and 199c. All nine
  full panels have enough training rows to avoid fallback at both
  settings.
* Removing 2005 leaves 4,879 to 5,096 forecasts. Refitting gives
  −0.001001 to −0.000095 without depth and −0.000970 to −0.000067
  with depth. This reversal of the original positive averages does
  not require reusing a target minute. It can still depend on other
  blocks. Removing the 2019 three-tag block as well leaves just the
  five fixed pairs and gives +0.000434 and +0.000038 respectively.

Selection changes the partner, coverage and training sample together.
This cannot isolate the effect of reusing minutes. There is still no
joint minute-level prey measurement for both tags. These data cannot
identify a common patch or show that one hunter reacted to another.

## Read and reproduce the scores

In [pairs.txt](pairs.txt), depth 0 omits depth. The omission codes
0 through 6 name 2005 day 199, 2017 days 182 and 186, and the 2019
blocks 241, 244/245, 254/255 and 259 in order. A dash means the
three-tag deployment is absent. U and V are the unsplit and split
losses. The summaries give the number of distinct panels, number
with positive gains and extrema after each omission. We refit after
every removal. There are nine full panels, 51 distinct single-block
removals and 16 distinct further removals after excluding 2005.

Use the [field environment](field.md#replay) and set D to the directory
containing its first three pinned files for [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Run from this directory.

```sh
out=$(mktemp)
python -IB pairs.py "$D" > "$out" && diff -u pairs.txt "$out"
```

[Enumeration](pairs.py) uses the field model. A separate
[checker](pairs_check.py) uses the [primitive XDR reader](field_check.py)
to reconstruct and compare all 11,082 direction and start records,
including both history flags, the cue, outcome and depth indicator.
It computes losses from frequency tables with rational arithmetic.
Counts matched exactly, and both losses and gains agreed within
1e-12 for all 152 panel and depth combinations.
