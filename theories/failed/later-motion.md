# T-276 | Fast openings and later movement

**Increasing the movement forecast by a quarter after five fast
clicks raised mean squared log error from .50855 to .51849 on
six later dates.** It helped 39 of 68 times but lost on four dates.
The sign depends on which dates are included. Retire this particular
transfer. **The loss depends on how we assign callers.** Requiring
an explicit nonfocal label reverses the average but leaves the gain
dependent on individual dates. The data do not settle whether the
wearer responds.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#by-the-letter-only) the
cue no longer raises the error: .515220 without it, .515217 with it. The
plan retires a saving of zero or less, so by the letter only the result
is now inconclusive. The error still rises on four of six dates. Two
losses below, on all 132 decisions and on 27 calls, become small
savings.

## What was transferred?

[#18](https://github.com/DenisSergeevitch/whales2human/pull/18)
used seven earlier dates. A fresh implementation recovered 376
forecasts, 64 fast openings, 26 wins and the leave-date-out errors
.399618 and .428788. We then fitted the history model once on those
376 and [froze the code](https://github.com/TeaOwl/whales2human/commit/f0fc377b2dcce1ba999e42cbfcd890f8c222d750).
No later observations enter scaling or fitting. The later dates are
separate from that training set but already used for
[F04](dive-state.md). This is exploratory.

At the fifth arrival from a local role other than 1 in
[S01](../../SOURCES.md#s01-dominica-dialogues), predict variability
in the acceleration magnitude of the presumed wearer B, role 1.
Use the natural log of its population standard deviation over ten
seconds starting one second later. This measures tag motion and can
include body movement and tag vibration. It gives no direction of travel.

Use B's two prior activity windows, depth and pitch, and annotated
starts by B and others. Apply the fixed 25% increase on the original
scale only if the first five clicks span less than half a second.
The [plan](../../experiments/later-motion-plan.md) specifies the
ridge fit and windows. A shared dive state or B already moving
could account for a gain.

## Six later recording dates

| Date and tag | Forecasts | Fast | Helped | History | With cue | Saving after rotating flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 091a | 25 | 17 | 9 | .347730 | .387187 | -.021337 |
| 2015-04-07 097a | 9 | 9 | 7 | .275394 | .173029 | +.102365 |
| 2015-04-10 100b | 36 | 12 | 9 | .438233 | .293168 | +.057406 |
| 2016-04-24 115b | 12 | 12 | 7 | .647977 | .684834 | -.036857 |
| 2016-05-12 133b | 41 | 10 | 4 | .985595 | 1.120940 | +.111971 |
| 2016-05-13 134a | 9 | 8 | 3 | .356356 | .451788 | -.091842 |

Average over fast openings within each date then over dates. Positive
saving means lower squared error. The observed saving was -.009943
against +.020284 after averaging all nonzero cyclic shifts in decision
order on each date. Each shift scores its newly flagged cases against
their own history forecasts. It preserves flag counts and cyclic order
but can exchange dive phases. On 097a and 115b every flag is positive,
so neither provides a within-date timing contrast. All 132 decisions
including unchanged forecasts gave .491589 vs .496723.

On S01 CSV line 3772 (133b, header line 1) the log forecast was
-4.229 and the target -6.574. Raising the forecast added 1.096 to
squared error. On line 3380 (115b) the forecast was -6.050 and the
target -4.515. The same update saved .636. Larger misses can outweigh
more frequent small wins.

## Dependence and timing

Removing one date gives savings from -.04095 (without 100b) to
+.01514 (without 133b). Omitting 134a also reverses the sign.
Both 133b and 134a have 12.5 Hz sensors despite the file suffix 13.
The other eleven tags have 10 Hz sensors. In a
[post-score check](../../experiments/later-motion-plan.md#after-transfer-scoring)
we kept the last available sample at each 10 Hz grid point for these
two tags. All rows stayed fixed. Error rose .98952 to 1.12507 on
133b and .31645 to .40757 on 134a, .50255 to .51181 overall.
This does not control hardware, bandwidth or behavioral differences.

| Separate check | Fast | Helped | History | With cue |
| --- | ---: | ---: | ---: | ---: |
| Sensors earlier by about half a second | 68 | 39 | .486406 | .493970 |
| Sensors later by about half a second | 68 | 38 | .545749 | .554225 |
| Remove possible focal matches on another tag | 58 | 34 | .514084 | .528279 |
| Onset depth over 5 m | 61 | 35 | .539087 | .557760 |
| B activity had not risen | 33 | 17 | .422977 | .461673 |

In 35 of 68 cases activity had already risen across the two prior
windows. Excluding these leaves losses under every single-date deletion.
The depth check cannot prove attachment and the timing shifts cannot
validate a clock origin.

## Coverage and attribution

| Tag | Rows / clicks | Wearer / other short | Competing / copy | Within 12 s | Missing window |
| --- | ---: | ---: | ---: | ---: | ---: |
| 091a | 119 / 798 | 56 / 1 | 6 / 0 | 31 | 0 |
| 097a | 44 / 238 | 15 / 0 | 3 / 0 | 17 | 0 |
| 100b | 173 / 973 | 55 / 1 | 16 / 0 | 65 | 0 |
| 115b | 45 / 229 | 7 / 1 | 2 / 0 | 23 | 0 |
| 133b | 158 / 911 | 1 / 0 | 20 / 2 | 94 | 0 |
| 134a | 42 / 269 | 17 / 1 | 2 / 0 | 12 | 1 |

Of 581 rows, 426 were other-role five-click candidates. Reject
competing marks through click five within 5 ms, potential copies
and closely spaced decisions before checking sensor windows.
One view per date prevents duplicate forecasts. Removing possible
cross-tag matches by prefix alone excludes 14 decisions including
ten fast ones. That check can remove genuine callers and cannot
detect missing assignments. On 133b the only role 1 row is a single
click. Prior counts there are especially uncertain. Annotations
cannot establish silence. Roles are local and do not independently
verify emitters, echoes or hearing. Using arrivals on B's recorder
avoids assuming a propagation delay between two clocks.

## What happens with explicit nonfocal labels?

After seeing the date scores we checked the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment).
All 157 sw133b rows there lack a Focal value, including all 41
decisions. A blank cannot tell us whether the wearer made the sound.
Keep training and predictions fixed. This [post-score check](../../experiments/later-motion-plan.md#attribution-audit-after-seeing-all-outcomes)
uses two annotations of the same encounters.

Matching REC, count, start and the first four gaps rounded to
microseconds gave 65 explicit nonfocal, 41 blank and 26 unmatched.
For 25 of those 26, the tag, count, onset and **all** gaps agree
within one microsecond but REC differs. These are all on 100b.
For example, sw100b002 and sw100b001_10029 can label the same
timing pattern. The remaining S01 line 2898 on 097a has five clicks.
At that onset S19A has seven, including gaps of 0.4 and 1.3
microseconds. We abstain. Neither join had focal or ambiguous
matches. The second join restores 24 slow openings and one fast one.

| Require Focal = 0 | Cases | Fast | Helped | History | With cue | Saving | Rotated saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same REC | 65 | 56 | 33 | .41566 | .40211 | +.01355 | +.01789 |
| Same REC, remove other-tag matches | 55 | 46 | 28 | .42230 | .41386 | +.00845 | +.01829 |
| Same tag and all gaps | 90 | 57 | 34 | .41862 | .40232 | +.01629 | +.00310 |
| Same tag and all gaps, remove other-tag matches | 80 | 47 | 29 | .42526 | .41407 | +.01119 | +.00351 |

With the same REC, 100b has only fast cases and shifting labels
cannot change its score. Restoring the other rows lets the flags
move. Both versions give a loss when 100b is dropped, with saving
−.01590. On dates with both tempos the same-REC check loses .06744
on 25 fast cases. The tag check saves .00339 on 37. Removing possible
other-tag matches turns that into a loss of .00511 on 27.
These results limit the interpretation of the six-date failure.
Neither join passes the original requirement to survive deleting
each date. A separate full-table scan reproduced both joins and
checked rotated savings by enumerating all different decision pairs.

@TeaOwl used Codex to implement the [replay](../../experiments/README.md#t-276-later-movement)
using [S06](../../SOURCES.md#s06-depth-and-posture) and
[S18](../../SOURCES.md#s18-tag-fields). A separate mark search,
scalar magnitude and standard deviation calculation and augmented
least-squares fit matched all 132 later row IDs, flags, targets and
forecasts within 1e-8. This verifies the calculation on the same data.
A further test needs new encounters with caller attribution from a
second tag, verified attachment and both tempos within each date.
