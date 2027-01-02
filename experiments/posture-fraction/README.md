# Does a smaller adjustment help?

**Every fixed positive reduction increases error on the three dates
together.** This closes one question left by [#2027](../../theories/failed/paired-posture.md)
on these records. It applies to a specific forecast of posture, not to
all possible responses. This is an [exploratory audit](plan.md) of used
encounters. Outcomes enter the bounds deliberately.

The parent predicts B's angular separation from A's frozen posture five
seconds ahead. Its forecast m weights the current angle by 0.8 and the
angle five seconds earlier by 0.2, both relative to the same A. When
gap two exceeds gap one in A's five clicks, try m times (1-r) for any
r from zero to one. Otherwise keep m. Angles describe pitch and roll
together, not physical separation. B may already be turning before issue.

## Degrees of absolute error saved against history

| Input | Fixed 20% | Best fixed | Per date | Per B tag | Per slow call |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | -1.786 | 0 | 0 | 1.319 | 6.109 |
| Whole posture (mixed coverage) | -1.507 | 0 | 0.060 | 1.390 | 6.202 |
| Same, excluding 090a gaps | -1.555 | 0 | 0 | 1.321 | 6.071 |

The best fixed change is zero even when applied regardless of rhythm.
Each column after the first gives an upper bound with access to the
answers. The parent requires at least one degree plus other checks.
Even fitting separately by date falls short. The larger tag-specific
gains depend on four cases on March 19. Without them the ceilings by
tag fall to 0 and 0.107 degrees. The two tags see different directions
of communication. S19A caller line 1350 on that day favors closing
(146.81 forecast, 82.85 observed), but line 1474 goes the opposite way
(90.71 forecast, 100.22 observed). FORK recurs across dates per #2027.

**Correction to my plan.** I misread the [#2669 columns](../posture-audit/decisions.csv).
The 1.323 loss is the mixed run. Whole posture gives 1.507. I used the
planned whole transformation throughout. It rotates pitch and roll together
but its roll calibration is uncertain. Excluding windows crossing the
repair boundaries gives the same counts and bounds here.

## Why this covers every fraction

For outcome y, each slow case contributes |m - y - rm|. This is convex
and linear between its bends. Check both endpoints and every in-range
1 - y/m for positive m. Observations carry equal weight within date,
dates equal weight overall. The right slope at zero is +m if y >= m,
otherwise -m, and zero for regular calls. Averaging the slopes gives
a second way to check whether any small reduction helps.

| 2015 date | Scored / slow | Published slope | Whole slope |
| --- | ---: | ---: | ---: |
| March 19 | 4 / 3 | 13.598 | 13.598 |
| March 31 | 50 / 21 | 2.330 | -1.953 |
| April 1 | 27 / 13 | 0.986 | 0.661 |

Both equal-date slopes are positive. On March 31 alone with mixed coverage,
15.03% saves 0.181 degrees. Leaving out March 19 gives 0.014 degrees
at 2.10%. Other single-date omissions, removing the largest depth run
(11 cases), moving both clocks by half a second either way, requiring
0.1 s rather than 0.5 s agreement, or using only pre-break windows
all give zero best common gain. See [all panels](output.txt). These
are sensitivity checks on three dates, not independent trials.

## What happens between calibration stays?

As @sergey-nechaev pointed out in [review](https://github.com/DenisSergeevitch/whales2human/pull/3647),
the whole-posture option rotates both angles on selected stays.
In 14 of 81 cases, including five slow calls, 090a supplies published
angles between stays. Windows wholly within gaps pass the boundary check.

For a post-review sensitivity check, keep spacing fixed and exclude any
case overlapping an internal gap in the [090a stays](../nose-axis/stays.csv).
Check the caller's trailing second or the recipient's full interval from
the first history sample through follow-up, according to 090a's role.
This targets 090a gaps only and does not certify other calibrations.

March 31 goes from 50 cases (21 slow) to 36 (16 slow). Its best reduction
falls from 15.03% to zero and its gain from 0.181 degrees to zero.
At 20% it loses 0.235 degrees. Across 67 retained cases (32 slow),
zero remains optimal even allowing a different fraction for each date.

## Coverage and replay

Reuse [#2027's selection](../paired-posture-plan.md) and [reader](../paired_posture.py).
Two views of a call count once. Of 245 compatible links, 107 fail roles,
four have competing wearer matches and 11 have another count. Of 123
five-click links, spacing removes 42 and no follow-up is missing.
Only two dates meet the parent class floor. The [clock skips](../../theories/failed/next-click.md)
affect both codas and sensors. Requiring all windows before them leaves
54 cases. We apply no extra shift. B's final mark plus one second gives
issue on a 10 Hz grid, with A frozen at its own final mark. Both use
trailing one-second vectors. Tag alignment and role assignment are
retrospective. No continuous audio verifies direct paths, caller, hearing
or response onset. A shared dive could drive both postures. New paired
dives with verified sources and both rhythms per listener are needed.

From the repository root use Python 3.10+, NumPy and SciPy. Put the
[Assayag et al. and DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV under DIR/S19A and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
MAT files for 078a/c, 090a/b and 091a/b under DIR/S06. The parent
verifies hashes (legacy S14 key for the identical S19A file). Use the
tracked [rotation table](../nose-axis/stays.csv). No manual alignment.

```
python -I experiments/posture-fraction/bound.py DIR
python -I experiments/posture-fraction/check.py DIR
```

Compare with [output](output.txt) and [check](check.txt). The second
solver minimizes weighted errors by linear programming, putting two
inequalities around each signed residual. It checks the gain columns
to 1e-8 degrees on 27 panels. Both methods share parent extraction.
