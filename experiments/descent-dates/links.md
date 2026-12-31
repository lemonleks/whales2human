# The timing rules allow only four comparisons, all on 31 March

[T01](../../theories/current/dive-intention.md) · [#14](../../theories/current/paired-descent.md)
· [Plan and dated checks](link-plan.md) · [Main output](link-results.txt)
· [Row pairs](witnesses.txt) · [Optimization](optima.txt)

**Before looking at either whale's movement, the 97 directed openings
in #14 can supply at most four fast–slow comparisons.** This is the
maximum using timing and direction alone. The movement screens in
the original study left zero actual matches. The rule required ten
matches across three dates and at least three new descents. These
recordings cannot reach the first two thresholds on those links,
even if every movement measurement is usable and every earlier
movement history matches. The listener question remains open.

**30 December follow-up.** [What if the caller labels could be resolved?](roles.md)
With the original single credits held fixed, the favorable timing
limit rises to 18 on three dates. The only possible fast opening on
19 March was a published miss. A positive contrast on every date
would still be impossible under the published role and outcome.

## Why four?

A link joins two tag views of one marked opening. A comparison uses
two links, one fast and one slower, with the same provisional caller
and listener. The fifth marks on the listener's tag have to be within
15 minutes. All selected decisions for that listener must be more
than 35 seconds apart. The [parent code](../paired_descent.py) applies
this spacing in first-arrival order.

| Date | Directed openings in #14 | Fast / slower | Most comparisons allowed by time and direction |
| --- | ---: | ---: | ---: |
| 29 April 2014 | 21 | 0 / 21 | 0 |
| 19 March 2015 | 4 | 1 / 3 | 0 |
| 31 March 2015 | 72 | 24 / 48 | 4 |

On 19 March the one fast opening goes in the opposite direction to all
three slower ones. On 31 March the two directions permit three comparisons
and one. Removing 31 March leaves zero. There are no independent dates on
which to estimate a rate or an uncertainty interval for a listener effect.

## Could another way of linking tags help?

We reconstructed the 273 two-tag links in #14. We excluded 45 with two
wearer credits, 114 with neither and 17 with competing marks. We checked
the resulting 97 against @lemonleks's [T-3074 list](../../tools/coda-pairs.md)
on the same three tag pairs. With the exclusions below the alternative
retains every one of the 97 and adds 25. The six [published forecasts](../../theories/current/paired-descent-sources.md)
remain linked in all lists. The published tag-end and 078c clock cutoffs
remove no directed link in any of these lists.

| Link selection | Openings | Upper bound from separate spacing checks | Maximum with joint spacing | Dates with a possible comparison |
| --- | ---: | ---: | ---: | ---: |
| Original #14 | 97 | 5 | 4 | 1 |
| T-3074 with exclusions | 122 | 5 | 4 | 1 |
| Generous union | 147 | 6 | 6 | 2 |

From 371 T-3074 links on the three tag pairs, five lacked a usable
opening, two had a split or duplicate flag, 45 had two wearer credits,
171 had neither, one disagreed on tempo and 25 had competing marks.
The last panel allows flagged and contested links, retaining the
five-click, sole-credit and tempo agreement requirements. It allows
one comparison on 19 March and five on 31 March. Even this count
falls short. It describes these two lists only. Additional annotations,
other assignments or other tag pairs could change the answer.

**Why five became four.** We initially bounded the count in each
direction by the smallest of three quantities. These were the number
of disjoint fast–slow matches, the number of well-separated fast
endpoints, and the same for slow endpoints. With 090a as provisional
caller the three bounds in #14 were 12, 4 and 7. Four fast and four
slow endpoints cannot all satisfy the spacing rule together. An
exhaustive search found three matches in that direction, and a
separate integer program confirmed optimality. This joint check was
added after the upper bound was known. The pre-specified upper bound
already ruled out the planned minimum.

The [coverage table](README.md#what-could-the-actual-dates-support)
gives a separate upper bound of seven on 19 March. That exercise relaxed
the second-tag requirement while keeping movement gates. Here we retain
two views and leave out movement gates. The two counts cannot be added.

## Does a disputed caller change the maximum?

**The example changes. The maximum stays at four.** The
[voice audit](../../theories/current/voice-marker.md) by @siriusfreak
flagged S01 lines 2100 and 2152 as possible label errors using the pulse
intervals of [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment).
We reused the two published row numbers only. The first example used
2100/2386. Removing both calls and both other views (2386 and 2437)
still allowed 2102/2388 versus 2065/2351 in the original list. The
other three comparisons in that example need no change.

| Fixed list | Links before and after dropping both calls | Maximum after both | Dates | Further links individually required for this maximum |
| --- | ---: | ---: | ---: | --- |
| #14 | 97 to 95 | 4 | 1 | None |
| T-3074 with exclusions | 122 to 120 | 4 | 1 | None |
| Permissive union | 147 to 145 | 6 | 2 | 1350/1501, 2063/2349, 2079/2365 |

Removing either call alone also left the maxima unchanged. All six
original forecast links survived. In both strict lists the four
comparisons still come from 31 March alone. No single further link was
indispensable in either list. Removing any one preserves four, although
each deletion may need a different substitute. This says nothing about
correlated errors across a bout. The extra date in the union depends on
1350/1501, the one fast opportunity on 19 March.

The [extension plan](assignment-plan.md) fixed these deletions after
the previous maxima were known. For every query, exhaustive search and
binary optimization agreed on the same links. To test necessity we
deleted each opening in one optimal solution in turn. Every other
opening already has a solution without it. See [the examples and all
counts](assignments.txt). Neither calculation verifies the caller.

## What changes under the original coverage code?

The first [clock check](assignments.txt) used the caller's first mark
and the published tag ends. It left 706.01 s of history margin and
183.95 s of end margin at the closest boundaries. That calculation
relaxed two details in the [#14 code](../paired_descent.py).

The parent checks the caller through its fifth mark and stops some
records 30 s before the estimated release. We [checked both restrictions](link-plan.md#28-december--check-against-the-parent-coverage-code)
using the earlier of each published limit and the buffered end.
This moves the limit for 090b from 32,480 to 32,455 s. We also retained
the 078c step cutoff. At 10 Hz the tightest nominal end margin became
1,590 ticks (159 s). With a five-second shift toward the limit it was
1,540 ticks (154 s). The minimum history margin across shifts was
7,010 ticks. All three lists retained every link, including the six
forecast links. The [stricter counts](coverage-ticks.txt) preserve
the 4, 4 and 6 ceilings.

A constant shift cancels in within-tag time differences when links
are fixed. Independent clock drift or different links could matter.
This check uses nominal boundaries. Missing sensor samples, attachment,
corrected posture and actual motion would require the raw traces.
The [posture guidance](../../tools/known-faults.md) applies to 090a/b.
A newly flagged gap in S429C search clicks on 078c and 119b concerns
a separate click list. Our analysis uses S01 dialogue marks.

The proposed [one-hour correction](https://github.com/DenisSergeevitch/whales2human/pull/4543)
by @sergey-nechaev concerns absolute tag start times, including 078a
and 090b. The [voice audit](../../theories/current/voice-marker.md)
also reports that mismatch. We group by recording code and use elapsed
`TsTo` and click intervals. The [link builder](../../tools/coda_pairs.py)
uses relative offsets for 078a/c and 090a/b. No `TagOnTime` field
enters this calculation. Adding an hour to elapsed marks would change
the time axis. A separate [surface-label fault](../../tools/known-faults.csv)
concerns 061b/c on 2 March 2015. Only 061b is in our inventory that
day, with no paired tag. We use no phase labels.

## Could an extra click disqualify another opening?

On 29 April 2014, S01 line 3514 on 119b has a disputed sixth click.
The [fault list](../../tools/known-faults.csv) credits @AlexVolkov31,
@weals-theater and @Waland2. See [the two readings](../../theories/current/gap-deadline.md)
and [our check plan](link-plan.md). The first five clicks determine
the opening. A later click could still exclude another opening if it
fell less than 2 ms from one of that opening's first five marks.

With the original six clicks and again with five, 119b had the same
92 openings and the same two contested openings. An independent decimal
scan of the other 91 found the nearest such mark 1.0661179 s away.
[No veto changed](extra-gap.txt). The opening inputs and vetoes are
identical, so the existing capacities hold for the fixed link lists.
This check does not resolve the actual click count or reconstruct the
published cross-tag table under different annotations.

## Limits and credit

We reused 3,030 annotations and 17,053 click marks on 13 tags over seven
development dates. Of these, 2,697 openings had four positive initial
gaps. We used the [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue
table by Sharma et al., Project CETI and the Dominica Sperm Whale Project,
the merged [S3092L](../../SOURCES.md#s3092l-cross-tag-links) table by
@lemonleks, and published limits for [S06](../../SOURCES.md#s06-depth-and-posture)
by Jacobs et al. See [#429](../../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test),
[the tag-end audit](../tag-off/README.md) and [the fault list](../../tools/known-faults.md).
Our work uses published labels, not a new caller assignment. Shared
clocks, direct paths, wear and hearing remain uncertain. In particular,
[disputed voices](../../theories/current/voice-marker.md) can make a
timing witness unreliable as an identification. A gap in annotations
cannot establish silence. No raw sensor trace or audio was rescored.

The next useful input is a blinded inventory of **same-direction** fast
and slow openings, with decision times, on new paired recording dates.
Check spacing on that inventory before using any withheld depth outcomes.

## Replay

From the repository root, set `S01` to the external dialogue CSV linked
in the [plan](link-plan.md). The scripts check both input hashes. If
the link file changes, pass the [pinned table](https://github.com/DenisSergeevitch/whales2human/blob/3fccf7ee9c55b8ca98ddd3d4600d9935decd7d79/tools/coda-pairs.csv)
as the second argument. No external files are included.

```sh
D=experiments/descent-dates
python3 -IB "$D/link_bound.py" "$S01" > /tmp/t01-links.txt
diff -u "$D/link-results.txt" /tmp/t01-links.txt
python3 -IB "$D/verify_links.py" "$S01" > /tmp/t01-witnesses.txt
diff -u "$D/witnesses.txt" /tmp/t01-witnesses.txt
python3 -IB "$D/check_optimum.py" "$S01" > /tmp/t01-optima.txt
diff -u "$D/optima.txt" /tmp/t01-optima.txt
python3 -IB "$D/assignments.py" "$S01" > /tmp/t01-assignments.txt
diff -u "$D/assignments.txt" /tmp/t01-assignments.txt
python3 -IB "$D/coverage_ticks.py" "$S01" > /tmp/t01-coverage.txt
diff -u "$D/coverage-ticks.txt" /tmp/t01-coverage.txt
python3 -IB "$D/extra_gap.py" "$S01" > /tmp/t01-gap.txt
diff -u "$D/extra-gap.txt" /tmp/t01-gap.txt
```

All diffs should be empty. Use Python 3.10+ and the standard library. The optimization and
assignment scripts also need NumPy and SciPy with MILP support. Tested on Python 3.12 and SciPy 1.17.0. The first script
certifies matching size with a vertex cover. The second reconstructs
the directed sets using decimal times. Their sorted row-pair hashes
match. The third uses those decimal links and verifies each optimum
by binary optimization. These are checks on the same recordings.
