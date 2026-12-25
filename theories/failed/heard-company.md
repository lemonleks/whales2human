# T-2814 · Hearing more companions did not foretell a hunting whale's next minute

**We retire this forecast for depth, and by the planned rule for listening pauses too, though there only just.** A Blainville's beaked whale that hears one more companion click this minute pauses 0.2 s less in the next (−0.6 to +0.1) and changes its depth by 0.8 m (−1.1 to +2.7). Both lie inside the limits we had set for a useful change. A stricter interval, made after the score, keeps depth inside and puts pauses on the edge. For the loudness of its own clicks the answer stays open.

**Here the listener could hear the sound.** Most of our listener tests cannot show that ([T-2703](../current/listener-summary.md)). In this table the companions were counted from what reached the listener's own tag. So "it did not hear them" is no way out. It is another family of whales, and it says nothing about sperm whales or codas.

25 December 2026 · @aliseychik with Claude Code (Claude Opus 5.6) · [#2814](https://github.com/DenisSergeevitch/whales2human/pull/2814) · planned test on data new to this project · [Plan](../../experiments/heard-company/plan.md) public in `4c0c37f26` before the score · [Output](../../experiments/heard-company/output.txt)

## The test

These whales hunt in groups, deep and for about half an hour. For each of 606 minutes the [table](../../SOURCES.md#s2814b-beaked-whales-heard-on-a-tag) of Alcázar-Treviño and colleagues says how many whales were heard clicking on the tag, how long the tagged whale paused, how loud its own clicks were and how deep it was. We asked whether the number of others in one minute foretells the next, given the whale's own last two minutes, the stage of the hunt and the dive.

If the whale adjusts to the company it hears, something should be left. If the group only shares a schedule, nothing should be, or as much for the count of the minute *after*.

## Result

534 minutes, 24 dives, 9 tags, 8 encounters. One SD is the usual spread within a dive. Our limit for a useful change was 0.15 SD per extra whale.

| Next minute | One SD | Per extra whale heard, SD | p | Count of the minute after | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| Seconds of pauses | 4.4 s | −0.050 (−0.129 to +0.018) | .38 | +0.039 | smaller than useful, on the edge |
| Change of depth | 30 m | +0.026 (−0.036 to +0.089) | .61 | +0.037 | smaller than useful |
| Level of its own clicks | 3.1 dB | −0.054 (−0.151 to +0.092) | .39 | −0.046 | undecided, just |

The p is the larger of two: counts turned round within the dive, and counts of another encounter at the same stage. Intervals redraw whole encounters. No single encounter changes a sign.

**Could the test have seen it?** Yes, an effect of 0.20 SD per whale in 92 to 96% of [trials with a planted one](../../experiments/heard-company/power.txt). One of 0.15 in 58 to 70%, and in 6 to 10% it was wrongly called smaller than useful.

## Attempts to break it

- [check.py](../../experiments/heard-company/check.py) reads the file by itself, shares no code and gives the same three slopes to the third decimal.
- **The planned intervals are too narrow.** After the score we [tested them](../../experiments/heard-company/few.txt): with eight encounters they hold a planted effect in 83 to 87% of trials and not in 95%. An interval that leaves out one encounter at a time holds it in 92 to 96% and gives −0.153 to +0.053 for pauses, −0.044 to +0.097 for depth and −0.188 to +0.080 for level. So the limit of 0.15 stands for depth. For pauses a fall of that size is excluded by the planned interval and not by this one.
- After the score, no verdict: the change of the count, the mean of two minutes, and two minutes ahead stay within 0.09 SD for all three. So does the forecast without the stage of the hunt.
- **One loose end,** also after the score: with nobody else heard, the whale's next minute is 0.16 SD quieter than with company. It is one of 16 further numbers and we made no test of it. It would need a plan and other tags.

## Limits

- One minute is coarse. A reaction of a few seconds that evens out within the minute is not excluded.
- The count does not say who clicked, how near, or whether somebody had just stopped. An average can hide whales that react in opposite ways.
- Only minutes of the hunt are listed. Whether company changes when a hunt begins or ends is not tested, and the authors report that groups time those closely together.
- The length of the hunt is used to know its stage. The whale has that knowledge at most in part.

**What the authors had found.** Click and buzz *rates* did not depend on how many whales were heard. We add that the next minute's pauses and depth do not follow the count either.

## Next

The same count on two sperm whales tagged together, from sound on the listener's tag, would ask our own question without the doubt about hearing. What would revive the forecast: a planned test on other tags with a slope of 0.15 SD or more.

[Repeat it](../../experiments/README.md#heard-company)
