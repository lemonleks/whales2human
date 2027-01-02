# With separate conversations, the extra-click contrast includes zero at no margin

T-5550 · [#5550](https://github.com/DenisSergeevitch/whales2human/pull/5550)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Original plan](plan.md) · [Reading choices](method.md) · [Exact results](results.txt)

**No robust increase.** Separating conversations that can restart
local role numbers gives an adjusted −0.84 to +1.31 percentage points
without a margin and −7.76 to −5.96 at 205 ms. The
[review correction and edge comparison](edges.md) locate most of
that change at the far ends of the windows. The ranges measure
recorder choices. They give no sampling uncertainty.

## Original analysis using recording boundaries

In five-second windows immediately outside a
flagged coda, entry of another listed role was 5.81 to 8.43 percentage
points more frequent after the coda than before it. Subtract the same
change for locally matched, unflagged controls and only **+0.29 to
+2.38 points** remain. With 205 ms of space on both sides, the adjusted
contrast is **−6.20 to −4.44 points** across every permitted recorder
choice. These are exact ranges over choices, not confidence intervals.

[The prior directional analysis](../ornament-time.md) measured changes
by row position. [The disagreement audit](../ornament-agreement.md)
showed how recorder choice can change ornament labels. Here we retain
whole local scenes, measure entry by elapsed time and explicitly
compare against nearby endings. The same 13 dates are reused.

### Which rows matter in the original analysis?

* The 3,840 rows carry 151 flags. Splitting within 219 recordings gave
  258 blocks. The 462 [T-3074 links](../../tools/coda-pairs.md) joined
  them into 211 scenes, with 171 single-recorder scenes, 39 with two
  and one with three. There are 1,649,267,441,664 choices of whole
  recorder panels. They reuse observations extensively.
* Before choosing views at zero margin, 38 rows failed the coda screen,
  968 failed bracketing and 36 failed the tie or role check. Of 89
  eligible flags, 52 had matches and 37 lacked them. The 834 control
  uses include reuse. The chosen panels contained 81–88 flags, of which
  49–52 had matches. CSV line 22 gave −1 relative to 15 controls,
  while line 140 gave +1 relative to seven.
* The 205 ms margin left 79–86 flags per panel, 48–51 matched.
  Unadjusted excess remained positive at +2.38 to +4.94 points.
  Restricting the zero-margin analysis to the longer margin's coverage
  still gave an adjusted +0.96 to +3.11 points. Moving the windows
  matters even with identical eligible rows.
* Even at zero margin, removing 26 March 2015 (085) put the adjusted
  range at −3.43 to −1.20 points. Removing 13 May 2016 (134) instead
  gave −3.10 to −1.00. The main comparison removes the extra interval
  from flagged codas only. Shortening control rhythms as well gave a
  different set of 25–26 matches and a negative zero-margin contrast.
  No panel was empty for the full comparison or the date omissions.

For each eligible row, a window starts with no active roles. Count at
most one entry per side. The raw score is the after indicator minus
the before indicator. Match within the block using normalized intervals,
then subtract the unweighted mean of the controls' scores from each
matched flag's score. In the output, 0 denotes the raw score and 1
the matched difference. The program carries the smallest and largest
total score for every attainable denominator through the scenes. This
suffices because choices across scenes are unrestricted. Day codes
come from local tag names. Bound 090 and 091 together for omissions.

The [disputed gap on line 3514](../../tools/known-faults.csv) cannot
change either contrast. Its date 119 supplied no eligible flags in any
view at either guard. The original reading is retained.

Only listed starts bracket these windows. Both tags can miss the same
calls. Echoes, role changes or missing annotations can mimic entries.
A single recorder choice can drop unique calls. The result cannot
exclude an effect in the animals. A stronger test needs continuous
recordings with caller and ending labels determined independently of
the subsequent activity.

## Reproduce

Use the entry `S01/sperm-whale-dialogues.csv` in the
[download manifest](../coda-in-progress/inputs.tsv) for the precise URL,
byte count and SHA-256 of the original CSV.

From the [S01 release](../../SOURCES.md#s01-dominica-dialogues) at
7228c8eed2cc27ddd23b74c51aeccec9d762389e obtain the dialogues CSV and
[ornaments.p](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/ornaments.p)
outside the repository. Credit Pratyusha Sharma, Shane Gero, Roger Payne,
David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with
Project CETI and the Dominica Sperm Whale Project. No separate flag-file
license was verified. No inputs redistributed.

Set DATA and MASK to the two file paths. Run here with Python 3.12,
standard library only. SHA-256 checks precede scoring. The mask is read
solely as verified literal bytes without deserialization.

```sh
python -I run.py "$DATA" "$MASK" ../../tools/coda-pairs.csv
python -I check.py "$DATA" "$MASK" ../../tools/coda-pairs.csv
```

Codex implemented the bound and verified byte-identical repeated output.
The second program connects rows directly by a graph, reconstructs entry
sets from scratch using rational times and enumerates all 64 distinct
combinations after collapsing choices with identical contributions at
each guard. All eight primary endpoints matched exactly.
