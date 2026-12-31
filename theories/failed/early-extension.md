# T02 · Could B anticipate the extra click?

27 December 2026 · @ormeilu with OpenAI Codex · [#3755](https://github.com/DenisSergeevitch/whales2human/pull/3755)
· [Frozen plan](https://github.com/ormeilu/whales2human/blob/d10b3c2cd1c746a6582d49ce4e17dd74ac578e56/experiments/early-extension/plan.md)
· [Shared rhythm](../current/shared-rhythm.md) · [Coda choice](../current/coda-choice-summary.md)

**Eight of 14 early starts preceded even the first complete gap.**
The model eventually warned on four of the 14. Two warnings arrived
after B had started and **two** beat B to the recorder. Neither early
warning provides good evidence that B could anticipate the extension.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
**six of these 14 were no extensions.** In A's *earlier* call a click is
[listed twice](../../experiments/s19a-rows/README.md). The program reads
a call up to its first gap below 15 ms, so this call counted 3, 4 or 7
clicks instead of 5 or 9, and the next one seemed to go on. Eight early
starts are left, on lines 11, 140, 1445, 2983, 3143, 3199, 3218 and
3903. Six of them preceded the first complete gap. The model warns on
five of the eight, three times after B had started and twice before. In
all, 35 prompt extensions from 32 rows remain of 42 from 39.

[The deadline audit](https://github.com/DenisSergeevitch/whales2human/pull/3731)
found 42 cases in which A repeated the rhythm of its earlier call and
added at least one click within 400 ms. In 14, B started by that
extra click. Could the rhythm itself have given advance notice?
Unlike [count at entry](count-at-entry.md), we make a prediction at
each successive A click, including calls that later break the rhythm.

## What was available when B started?

Take n from A's previous call. At each click from two through n, so long
as each gap stays within 20% of its earlier counterpart, estimate the
chance of repeating through n and adding a prompt click. Compare the
frequency of this form at the same n and click position on other date
groups with the frequency among 25 similar openings there. A warning
means the nearer examples at least double the estimated odds. It does
not certify length. Even click n+1 establishes only a lower bound.

Rebuilding the [T-392](../current/extra-click.md) follow-up gave
1,093 repeated openings with a B clock running, including four pairs
where A continued too late to count and 42 prompt extensions from 39
A rows. Of those 42, three lacked a B start in range. Among the 39
known starts, the extra click led 25 and a warning led 16. Two
warnings arrived late and 21 were absent. Allowing 100 ms extra
travel leaves 23 and 16 leads respectively. No compared margin was
within 7 ms of zero. Of the 14 early starts, two followed a warning,
two preceded one and ten had none.

Here are all 14, with CSV line numbers including the header. Positive
time means the click came first. A dash means no warning through n.
The last column flags a mark within 7 ms of another row anywhere in
the five rows used, even after the decision.

| Tag | A → B | B minus click two, ms | First warning click | B minus extra, ms | Close |
| --- | --- | ---: | ---: | ---: | --- |
| 061b | 11 → 12 | -181.601 | – | -827.513 | yes |
| 061b | 140 → 141 | +161.450 | 2 | -113.142 | no |
| 061b | 782 → 783 | -195.308 | – | -591.625 | no |
| 061b | 1200 → 1201 | +106.379 | – | -115.068 | yes |
| 078a | 1445 → 1446 | -262.792 | 2 | -1245.942 | no |
| 085a | 1701 → 1702 | +446.767 | – | -382.967 | yes |
| 090a | 2199 → 2200 | +540.411 | – | -122.717 | no |
| 100b | 2983 → 2982 | -310.056 | 4 | -943.578 | yes |
| 103a | 3139 → 3140 | +349.592 | – | -688.008 | yes |
| 103a | 3143 → 3144 | -78.320 | – | -932.924 | yes |
| 103a | 3199 → 3200 | -182.848 | – | -1004.414 | no |
| 103a | 3218 → 3219 | -28.750 | – | -920.867 | no |
| 114b | 3417 → 3418 | -43.275 | – | -670.925 | yes |
| 134a | 3903 → 3904 | +202.156 | 2 | -420.948 | yes |

* **140 → 141.** Click two led B by 161.450 ms. The estimated chance
  went from 1.03% to 7.41% (one extension in 25). Even zero in 25
  would trigger this warning. Line 139 already owned the forecast for
  B's interval starting at 138, so 140 cannot claim a new B trial.
* **3903 → 3904.** Click two led by 202.156 ms. The estimate rose from
  10.22% to 22.22%. Raising B's predicted chance of lateness from
  14.81% to 25.81% hurt. B returned on time. Lines 3900 and 3899 in
  the history have marks just 0.036 ms apart. This example drops out
  in the whole-row check.
* **2199 → 2200.** There was over half a second from click two to B
  but no warning. B started 122.717 ms before the extra mark.

## Why did the warning fire so often?

Among 1,238 A rows, the rule warned on **889**, including only 17 of
39 actual extensions. That gives 872 false alerts and 22 misses. No
first warning reached 50%. Of 4,663 predictions, 646 lacked 25 peers
and kept the baseline. Mean squared probability error (Brier score,
lower is better) rose from **.041953 to .042695**. Average first
within each A row, then within group, then equally over groups.

**Post hoc arithmetic check.** Adding one success and one failure to
both estimates sets a floor of 1/27 among 25 neighbors. If the smoothed
frequency is at most 1/53, even this floor doubles the odds. In **817
of 889** first warnings the threshold would pass regardless of which
neighbors were picked. In 592 there actually were zero positive
neighbors. Of the 17 hits, 15 were automatic by this test. Only the
warning on 3903 among the two early leads needed positive neighbors.
We retain the planned rule and its errors.

## Did the warning help forecast B?

At click two, give B 1.25 times its previous start interval from its
last start. Using its pace and phase, A's recent timing and count and
local activity, predict whether B will miss that deadline. Double the
odds of lateness on a warning. A missing return within 12 seconds of
B's last start is unknown. A return before the deadline counts as on
time however early it comes.

From 3,933 [S19A](../../SOURCES.md#s19a-retagged-deployment) rows we
set aside 862 alternate views. The 189 blocks contained 17,183 visible
marks, with 50 rows truncated. Of 3,071 starts, 599 lacked a reference
in range, 11 failed its count or quiet check, 290 lacked a qualifying
second click and 933 lacked a B clock. The remaining 1,238 openings
gave 1,384 pairs. By click two, 34 deadlines had passed (23 warnings),
168 more had a B start (115 warnings) and 50 more had a collision (31
warnings). No restart exclusions. Of the remaining 1,132, 166 repeated
an interval already claimed and 148 lacked follow-up. We scored 818
different B starts from 805 A rows. Late returns were 109/593 with
warnings and 37/225 without.

| Date | Extensions / repeats | B by extra | Warned before B among early | Late / scored | Warned at two among scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 106a | 0/15 | 0 | 0 | 0/12 | 5 |
| 2014-04-24 114b | 1/15 | 1 | 0 | 2/18 | 18 |
| 2014-04-29 119a | 0/14 | 0 | 0 | 2/9 | 9 |
| 2015-03-02 061b | 20/528 | 4 | 1 | 77/398 | 287 |
| 2015-03-19 078a | 2/49 | 1 | 0 | 12/48 | 41 |
| 2015-03-26 085a | 4/165 | 1 | 0 | 18/121 | 112 |
| 2015-03-31 090a | 1/101 | 1 | 0 | 6/60 | 15 |
| 2015-04-01 091a | 2/49 | 0 | 0 | 7/37 | 16 |
| 2015-04-07 097a | 0/13 | 0 | 0 | 0/13 | 13 |
| 2015-04-10 100b | 3/71 | 1 | 0 | 11/53 | 44 |
| 2016-04-12 103a | 6/23 | 4 | 0 | 4/18 | 9 |
| 2016-04-24 115b | 1/15 | 0 | 0 | 2/11 | 7 |
| 2016-05-12 133a | 0/18 | 0 | 0 | 1/9 | 9 |
| 2016-05-13 134a | 2/17 | 1 | 1 | 4/11 | 8 |

Nine groups had both states. Equal-group Brier rose from **.125636 to
.134917**. Moving warnings forward one scored position within each
conversation and ordered role pair changed 108 decisions and did less
harm (.132515). Using only automatic warnings gave .134176 post hoc.
Perfect predictions on all warned rows could have saved .097036.
Neither planned update saved the required .005. Retire both rules.

Leaving out each group and refitting gave savings of −.002267 to
−.000208 for A and −.011624 to −.005840 for B. Without 061b, which
supplied 398 scores, the savings were −.001951 and −.011143. None of
the remaining ten early starts then had advance warning. Dropping
close marks offline left one advance warning in six early starts and
13 extended pairs overall. A still lost .000985. **B reversed direction**
on 443 returns (.162712 to .157900, shifted .158623), saving .004812.
This screen uses future marks and can preferentially remove overlaps.
It cannot serve as a live selection rule.

## Limits and replay

Exploratory reuse of the Dominica Sperm Whale Project recordings in
[Assayag, Gero, Paradise and Diamant's retagged table](../../SOURCES.md#s19a-retagged-deployment).
Take one tag per date and hold out the whole date, joining March 31 and
April 1. Other tags, transcripts and sensor views add no new encounters.
Local labels can mix voices, especially on 061b. Surface annotation
loss, shared clicks, masking and echoes remain possible. A direct path
to the recorder cannot take longer than going via B at the same sound
speed. The lead at the recorder is thus an upper limit under that model.
No verified receiver, path, movement, reaction time or clock error bound.
These tests cannot say B heard A or ignored it. A may be following B,
or both may share a pace. On new synchronized pairs, measure arrivals
at B and prior movement, and require a warning to beat a frequency
estimate with comparable smoothing before testing B's response.

Use Python 3.10+ and the pinned CSV path in place of CSV. Terms for
the table are unclear. No data redistributed or manual case choices.
Codex wrote and ran both scripts. No changes to the frozen forecasts.

    python3 -I experiments/early-extension/score.py CSV --rows
    python3 -I experiments/early-extension/check.py CSV

[Score](../../experiments/early-extension/score.py) lists each issue,
all 42 pairs with warning and extra margins in ms (only extra if no
warning, empty if unknown), and every B forecast. It checks prefix
truncation and insertion at the decision boundary. The fit lines give
A baseline, update and saving, then B baseline, update, rotation,
ceiling, saving and mixed groups. The [recount](../../experiments/early-extension/check.py)
starts with B intervals and uses integer ticks and rational scores.
The first precision check stopped at a gap finer than the chosen unit.
Using exact decimal conversion at 10²⁴ ticks per second reproduced all
42 line triples and first-warning indices and both pairs of primary
scores within 10⁻⁹. This checks arithmetic on the same recordings.
