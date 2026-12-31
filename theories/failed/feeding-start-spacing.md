# T01 · Does feeding-start spacing forecast repeated starts on another tag?

**Retire this forecast.** The two patterns on A contain the same number of
marked minutes and end with a marked start. After adjacent marked minutes
(011), B had marked starts in both of the next two minutes in **65/187**
windows. After separated marks (101), B did so in **65/179**. The pattern
saved only **0.000126** Brier loss against the joint-history forecast and
the second whale's own history gave the lowest error.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots the pattern costs .00028 instead of saving
.00013, with the affected dives left out it costs .00003. The forecast
stays retired.

@SeiOkami with OpenAI Codex · [PR #1495](https://github.com/DenisSergeevitch/whales2human/pull/1495)
· [T01](../current/dive-intention.md) · [Frozen plan](../../experiments/buzz-package-repeat-plan.md)
· [Replay](../../experiments/README.md#feeding-start-spacing-and-repeated-starts)

## What was measurable

Use Wensveen et al. (2025) and the 3S-2019-OPS crews' [S160W minute data](../../SOURCES.md#s160w-norway-2019-paired-tags).
An explicit zero permits ongoing buzzes, regular clicks and undetected starts.
A positive minute can contain multiple starts. The pattern describes the spacing
of marked minutes. B's endpoint is the recurrence of marked starts over two
minutes, with no requirement that it had started in the minute before issue.
[#810](restart-repeat.md) tested one later start conditional on a previous B
start; [#374](buzz-recency.md) varied recency for a one-minute outcome.

The deployment audit [#164](two-tags.md) identifies distinct tag wearers for
these four pairs and excludes double-mounted devices. [#401](norway-pair-separation.md)
reports independent evidence of sustained proximity only for 241a/b. Both
directions and any overnight continuation stay together. The archive
annotations assigned starts on wearer audio before this analysis. Exact onset,
echoes, clock error, direct paths, received level and B's audibility cannot be
resolved by the minute table. The last A minute ended **66.2–113.8 s** before
B's forecast on the recorded clocks. This checks order at the recorder.

H uses B's earlier depth, vertical movement, stroke counts, recent starts,
deep-time proxy and exposure flags. C adds A's movement, earlier starts and
exposure flags, plus the depth and time gaps. That alternative allows B to
continue its own pursuit and allows both animals to be in similar foraging
conditions. F adds the contrast between 011 and 101. Both classes already
imply two positive A minutes and a positive latest A minute. Conditions such
as shared prey are unobserved. Retrospective coverage metadata restricts the
eligible windows.

## Forecast results

Brier loss is squared probability error. Lower values are better.
Standardization and ridge fitting use three pairs and forecast the fourth.
Average loss across the two directions before averaging the four pairs.

| Pair | Forecasts | B repeats after 011 | B repeats after 101 | H | C | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 192 | 36/97 | 38/95 | .172269 | .216830 | .216786 |
| 244a/245a | 43 | 3/20 | 1/23 | .079398 | .134176 | .133971 |
| 255b/c | 51 | 12/27 | 9/24 | .118492 | .140479 | .140226 |
| 259a/b | 80 | 14/43 | 17/37 | .174594 | .180765 | .180762 |
| **Equal-pair loss** | **366** | **65/187** | **65/179** | **.136188** | **.168062** | **.167936** |

There were 8,774 candidate B boundaries. Of these, 1,748 failed B history,
3,022 failed A history, 76 failed lead, 1,909 had shallow or missing
endpoint depth and 1,651 lacked the target A patterns. Both outcomes were
observable on 366 of 368 issued opportunities. All four pairs cleared
the support gate. F beat C by less than .000254 on each pair. It beat H on
zero pairs. Its diagnostic coefficient was positive in only one of four
folds. The C minus F gain ranged from .000084 to .000167 when any one pair
was omitted with predictions held fixed. The planned threshold was .001
against both baselines. Four reused pairs give little information about
between-encounter uncertainty and overlapping minute windows are dependent.

On 241a, the 101 pattern starts at mtab row 28483. On 241b (row 29825),
both following minutes had marked starts. Adding the pattern lowered
the assigned probability from .2003 to .1853 and increased squared error
by .02427, the largest individual loss relative to C on the full cohort.
In another direction-of-update error on the same recipient, 011 at
A row 28799 raised .8852 to .8949 for B row 30141, where there was no
two-minute repeat. The local replay lists all scored rows and errors can
be calculated from the outcome and model columns.

## Negative timing control

Move the B forecast and its outcome eight minutes earlier. This places the
end of B's two-minute outcome **66.2–113.8 s before the entire A pattern**
on the source clocks. Build the comparison from the histories available at
that earlier decision. Only the diagnostic model uses the later A pattern.
Both temporal comparisons use the same 274 windows. Of 92 post-only
windows excluded here, 78 failed the earlier depth screen, 10 the
earlier A-history screen and four the earlier B-history screen.

| B outcome | B repeats for 011 | B repeats for 101 | H | C | F | C minus F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| After A pattern | 55/138 | 56/136 | .141503 | .184716 | .185585 | −.000868 |
| Before A pattern | 55/138 | 64/136 | .193309 | .215787 | .219583 | −.003796 |

F worsened the joint comparison at both times. The raw rate difference
was already present before the package, and varied in sign by pair.
This control provides no positive forecasting result and does not identify
which common process generated the variation.

The main scorer verifies each candidate's eligibility and features after
discarding future rows and blanking incomplete marks. A second implementation
reconstructs the full cohort and reports equal results from the source
locators and an augmented least-squares fit. This independently verifies
the calculation on the same four reused encounters. The first output
attempt stopped at a console encoding error. The subsequent ASCII-only
print fix changed no scoring code.

**Next test.** Use new simultaneous, independently attached tags with
verified received arrivals and time-resolved wearer starts. Compare
foraging opportunities at matched stages of the dive and account for
the earlier behavior of both animals. No discovery or progress check changes.
