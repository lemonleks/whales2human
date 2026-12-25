# Plan · When a hunting whale hears more companions, does its next minute change?

Owner @aliseychik with Claude Code (Claude Opus 5.6). Committed before any score on the true alignment. 25 December 2026.

**Question.** Blainville's beaked whales hunt in groups. For each minute of a hunt the table of Alcázar-Treviño and colleagues (2021, [doi:10.5061/dryad.gqnk98sm0](https://doi.org/10.5061/dryad.gqnk98sm0), CC0) counts the whales heard clicking **on the tag of one of them**. Does that number foretell what the tagged whale does in the next minute, beyond its own last two minutes and the stage of the hunt?

**Why this table.** [T-2703](../../theories/current/listener-summary.md) names a gap in the sperm whale work: no page shows that the listener could hear the sound. Here it could, for the count is made from sound that reached its own tag. It is another family of whales, so this is a control for our listener question and no result about sperm whales or codas.

**Two explanations.** (1) A whale adjusts to the company it hears, by listening pauses, by moving or by clicking louder: then the count of the last minute foretells the next one. (2) The group only shares a schedule: then the count goes with the stage of the hunt, and once that and the whale's own state are known nothing is left, or as much is left for the count of the minute *after*.

**Closest results.** The authors found click and buzz *rates* independent of the number of whales heard. They did not ask about the next minute. Here: [T-2389](https://github.com/DenisSergeevitch/whales2human/pull/2389), hunting sperm whales click alike with or without company. No recording is shared with any page of this project. The nearest species page, [T-2750](../../theories/current/diver-yardstick.md), uses depth records of other whales without sound.

**What I have seen.** The column names, the first eight rows of the table, the number of minutes per dive and the count of whales in every minute. The other three columns were used only against shifted counts, to measure sensitivity.

## Rules

- **Cases:** 24 dives, 9 tags, 8 encounters. Two tags of 21 October 2005 (`md05_294a`, `b`) are one encounter. A case is the end of minute *t*, with minutes *t*−1 to *t*+2 in the same hunt. That gives 534.
- **Heard:** number of vocalizing whales less one, the tagged whale.
- **Three targets in minute *t*+1:** seconds of clicking pauses, change of mean depth from minute *t*, apparent level of the whale's own clicks. Each is divided by its standard deviation within dives.
- **Known before:** pauses, level and depth of *t* and *t*−1, share of the hunt gone by and its square, and a constant for every dive. The length of the hunt is known only afterwards, which favors the baseline.
- **Score:** least squares slope of the target on *heard* in minute *t*.
- **Chance:** (a) the counts of each dive turned round by a random number of minutes, (b) the counts of a dive of another encounter at the same share of the hunt. 4,999 draws each. The **larger** two-sided p counts.
- **Interval:** whole encounters redrawn.
- **Backward:** the same slope for the count of minute *t*+2. Difference with (a).

## Verdict for each target

- **Foretells** if p ≤ .05/3, the sign holds without any one encounter, and the slope beats the backward one with p ≤ .05.
- **Smaller than useful** if not, and the whole interval lies within ±0.15 SD per extra whale. I call 0.15 useful because the count runs from 0 to 5: three whales more would then move the next minute by about half its usual spread.
- Otherwise **undecided**.

## What could this study detect?

[power.txt](power.txt): with the counts shifted and an effect planted, 0.20 SD per whale is found in 92 to 96% of 200 trials and 0.15 in 58 to 70%. With nothing planted it never passed, and the answer "smaller than 0.15" came in 80 to 82%. With 0.15 planted that answer came wrongly in 6 to 10%.

**Limits known now.** Eight encounters are few for an interval. The tag hears loud and near whales more easily, and a whale that pauses may let its tag hear more: the pauses of minute *t* are in the baseline for that reason. A count cannot say who clicked, how far away, or whether the listener attended. A minute is coarse.
