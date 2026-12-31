# T01 · Does an uneven call opening predict a more horizontal turn?

**Retire this forecast.** Adding opening unevenness increased prediction
error on both sets of previously studied Dominica dates. Repeating the
wearer's previous balance of horizontal and vertical turning beat both
fitted models. This is an exploratory test of a tag measurement.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
repeating the last balance beats only one of the two models on the later
dates: .209046 against .208137 and .209260. With the joined codas cut
apart too it beats both again. The forecast stays retired.

@SeiOkami with OpenAI Codex · 2026-12-22
· [#1353](https://github.com/DenisSergeevitch/whales2human/pull/1353)
· [Plan before scoring](../../experiments/turn-allocation/plan.md)
· [Replay](../../experiments/README.md#turning-in-heading-versus-pitch)
· [T01](../current/dive-intention.md)

At one second after a three-click opening marked as another voice on
the wearer's tag, we predicted how its forward axis would turn over
seconds 2–6 after onset. The target was the log ratio of horizontal to
vertical RMS turning per one-second step, with a degree added to each
component. Horizontal steps use wrapped heading change scaled by the
cosine of midpoint pitch. Vertical steps use pitch change. A larger
value means the tag turned more in heading relative to pitch.

[#1307](turn-excess.md) measured excess path length during the same
windows. This comparison specifies which direction contributed to
the turning. Both models used the wearer's motion in both directions
before issue, pressure, posture, recent calling activity and time from
click one to three. Only the updated model knew how far click two lay
from the midpoint. We expected a positive coefficient and at least 1%
lower equal-date MSE on development dates, with a gain on later dates.

| Panel | Windows / dates | Repeat | History | Add unevenness | Relative savings |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development dates | 575 / 7 | .226396 | .248639 | .249242 | −0.243% |
| Later dates, also studied previously | 131 / 5 | .212841 | .213119 | .214212 | −0.513% |

The all-development slope was positive (+.01018 per training standard
deviation), but the cue reduced loss on only 306/575 development and
58/131 later windows. The largest added error was on S19A line 376.
History predicted +.216 and the sound model +.297 against an observed
−.466. Later line 3471 went the other way, +.301 to +.288 against +1.457.
The replay returns every scored row and both errors.

| Date / tag | Windows | History | Add unevenness |
| --- | ---: | ---: | ---: |
| 2014-04-16 / 106a | 9 | .124307 | .121995 |
| 2014-04-24 / 114b | 11 | .368129 | .375798 |
| 2014-04-29 / 119b | 24 | .240654 | .239900 |
| 2015-03-02 / 061b | 303 | .214453 | .214661 |
| 2015-03-19 / 078a | 45 | .244517 | .244248 |
| 2015-03-26 / 085a | 65 | .186554 | .186495 |
| 2015-03-31 / 090b | 118 | .361856 | .361600 |
| 2015-04-07 / 097a | 14 | .335328 | .335996 |
| 2015-04-10 / 100b | 48 | .223821 | .224356 |
| 2016-04-12 / 103a | 36 | .159218 | .156765 |
| 2016-04-24 / 115b | 22 | .300176 | .306444 |
| 2016-05-13 / 134a | 11 | .047051 | .047497 |

Deleting the largest date (303/575 windows) before training and scoring
gave only +.000774 absolute MSE savings. The development leave-one-date
range was −.001490 to +.001447, with jackknife SE .002539. On later dates
the range was −.001979 to +.000201 with SE .001419. A within-excerpt
rotation of the cue equalled or beat the observed development score in
382/999 draws (add-one tail .383). Moving the movement and activity
windows 8 s earlier gave −.270% and +.078% relative savings. A −0.1 s
sensor shift raised development savings to +.418% and gave −1.165% on
later dates. At +0.1 s the changes were −.089% and −.552%. Omitting tags
with heading flags left both panels negative.

Some turning was already underway. Of the 242 early and 74 later
horizontal-dominant outcomes, 151 and 59 followed four-second prior
windows with the same dominance. All compared windows were scheduled
using the same past-only gates. Of 2,423 development and 438 later rows
in the selected views, 848/141 were wearer calls, 24/14 lacked a usable
prefix, 805/123 had competing marks, 16/0 failed pre-issue sensor
coverage and 155/29 were too close to a previously issued forecast.
There were no losses after issue. The scored rows came from 99 and 31
source excerpts before screening, with all simultaneous views grouped
by date. Continuing trains were common. At the descriptive imbalance
cut of one third, 2/18 and 1/1 uneven trains extended beyond issue,
versus 314/557 and 54/130 other trains. Those later marks played no role
in issue-time eligibility or either forecast.

## Source support and replay

The original recordings are from the Dominica Sperm Whale Project.
Assayag and colleagues' [S19A](../../SOURCES.md#s19a-retagged-deployment)
supplies onsets, gaps and retrospective source labels. Jacobs and
colleagues' [S06 v2](../../SOURCES.md#s06-depth-and-posture) supplies
depth and posture. We used release cuts on the development sensors
and excluded training dates with the same known wearer. We used the
same recordings and versions as [#1307](turn-excess.md) and scored no
new encounters. We publish only source locators and derived summaries.

Across 37/706 windows, a matching click train on a second tag was
assigned to its wearer. The per-date linked losses were .681674 to
.681874 on 119b (4), .027535 to .027392 on 078a (1), and .418459 to
.417980 on 090b (32). Decoy clock offsets of 1–10 seconds in either
direction produced zero unique links. These matches support provisional
caller credit. Audio would be required to verify direct arrivals,
rival echoes, masking and filtering delay. The later tags lack release
flags. Tag clock time and rotation do not establish perception,
caller bearing, swim direction or a new maneuver. The next test
needs synchronized recordings with direct arrival and both animals'
movement before the call on new pairs.

The [checker](../../experiments/turn-allocation/check.py) rebuilds the
same cohort via #1307's selector, verifies the motion ratios by scalar
heading and pitch calculations, and independently refits via augmented
least squares. All 706 predictions and losses agreed within 1e−9.
