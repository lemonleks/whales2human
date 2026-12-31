# T-31 · Can a slower opening predict a change in roll?

**Adding the other voice's tempo made the five-second forecast slightly worse.** After slow openings the wearer changed roll by at least 10° in 148/304 windows (49%), against 13/33 (39%) after fast ones. That pooled difference did not translate into better predictions across dates. Retire this particular forecast. The recordings leave open whether better identified callers or a different context would give different results.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides) the tempo no longer makes the forecast worse. It saves .0006, where it had cost .0051. Without the disputed forecast it saves .0006 too. The plan asks for .01, so the forecast stays retired. But this is a forecast of roll, and the roll of the repair [failed its checks](../../experiments/posture-audit/README.md#what-this-cannot-clear). So the new numbers are open.

[@levdikpavel · PR #31](https://github.com/DenisSergeevitch/whales2human/pull/31) · Exploratory reuse of [Sharma et al. dialogue annotations](../../SOURCES.md#s01-dominica-dialogues) and [Jacobs et al. tag measurements](../../SOURCES.md#s06-depth-and-posture). Codex chose the question, froze the [plan](https://github.com/levdikpavel/whales2human/blob/1c6b912f916256c04aaeac05ec268a3bbc73d430/experiments/roll-plan.md), implemented the [replay](../../experiments/README.md#recipient-roll), challenged the result and independently recomputed it. All calculations share recordings.

**Tried on planted answers, 25 December 2026:** this test [mostly rejects the idea even when every whale answers with a move of ordinary size, so the rejection reads as "not shown"](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## The prediction

Roll is rotation around the whale's long axis. It can change even when the head points the same way. [W02](../../discoveries/dive.md) linked fast openings to the **caller's** travel. I expected more banking by the potential recipient after a slower opening, allowing for the wearer's earlier motion and shared activity.

At the fifth click reaching the wearer's tag, call the opening slow if at least half a second has elapsed since click one. Predict whether the wearer's roll five seconds later differs by ≥10° on the shorter arc. A roll followed by a return can go undetected. The comparison model knows depth, pitch, orientation, prior movement including roll since click one, and recent annotated activity. The second model adds just the slow flag. Both train on all other eligible dates. The score is mean squared probability error (Brier), averaged equally across dates. Lower is better.

| Date / tag | Fast events | Slow events | History | With tempo | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 / 119a | — | 4/10 | .30498 | .30490 | +.00007 |
| 2015-03-02 / 061b | 3/12 | 72/153 | .34226 | .36541 | −.02315 |
| 2015-03-19 / 078a | 3/5 | 12/22 | .23871 | .23746 | +.00125 |
| 2015-03-26 / 085a | 4/13 | 26/73 | .22106 | .22603 | −.00498 |
| 2015-03-31 / 090a | 3/3 | 34/46 | .23252 | .23101 | +.00151 |
| Counts and date means | 13/33 | 148/304 | **.26790** | **.27296** | **−.00506** |

Four dates had both tempos, both groups exceeded 20 windows and there were 161 events. The [first run](https://github.com/levdikpavel/whales2human/commit/ad6f020) missed the planned +.01 gain and all five slow coefficients were negative. The date jackknife SE was .00657. Refitting after deleting each date gave gains from −.00964 to −.00017, including −.00143 without March 2 (165/337 windows). Five dates give little precision about the population effect.

Rotating tempo labels within tag and five-minute blocks gave mean gain −.00263. **813/999** shifts did at least as well (corrected tail .814). Only 12/43 blocks contained both tempos, covering 133 windows. This weak control keeps much of the original shared activity. Correlated windows and reused training dates limit inference.

## What was already happening?

[Earlier movement](descent-command.md) is a serious rival. In a [follow-up check](../../experiments/roll-checks.md), 104/163 windows with ≥10° roll change **before click one** reached the same threshold after click five, versus 57/174 others. This is a count of preceding motion, without assuming one continuous maneuver. In the five seconds ending at click five, 107/161 subsequent events already had a change that large.

Both planned models lost to always predicting 50% (.25). Replacing the three roll-change features by a single prior five-second event flag also failed (.27663 → .27771). In a final diagnostic we simply counted events on training dates for the same prior flag. That improved on .25, but splitting those counts by tempo again **increased error from .24135 to .24523**. Every test window had support, with 8–147 training windows per subdivided cell. This comparison omits other context.

## Attempts to break the result

| Planned check | Events/windows | History | With tempo | Gain |
| --- | ---: | ---: | ---: | ---: |
| Prior five seconds and since first click both <5° | 19/94 | .17042 | .17465 | −.00422 |
| Pitch also stays within bounds through follow-up | 156/331 | .28157 | .28294 | −.00136 |
| Alternate recorders | 141/337 | .21608 | .22334 | −.00726 |
| Sensor window 0.5 s earlier | 148/335 | .25131 | .24402 | **+.00729** |
| Sensor window 0.5 s later | 157/337 | .23645 | .24077 | −.00432 |
| Exclude competing marks within 50 ms | 126/263 | .29102 | .29220 | −.00118 |

The earlier alignment improves all five date scores. It misses +.01 and all slopes still point opposite to the prediction. Timing matters. The settled subset has only 14 fast openings and is inconclusive. The future pitch filter is retrospective. Alternative recorders can change which whale is observed.

At probability .5, tempo changed 12 classifications, fixing three misses and adding nine (142 → 148). See the [row replay](../../experiments/README.md#recipient-roll). S01 row 1760 had only 1.77° of prior change and 0.25° after five. Tempo raised the prediction from .450 to .545, a false alarm. On row 1907 it rescued a miss (.446 → .538 for 10.29°). The decision rule uses probabilities throughout.

## Can we establish two animals?

The primary screen used 13,973 marked clicks in 2,491 rows, one tag per development date. Exclude 1,458 other roles and 184 role-2 rows short of click five. Of 849 openings, 104 had competing marks, 18 lacked usable coverage before the release cut, 196 had steep pitch and 194 fell within five seconds of an accepted forecast. April 16 and 24 yielded zero. The six [spent dates](../../experiments/README.md#which-recordings-count) stayed out.

[S01](../../SOURCES.md#s01-dominica-dialogues) used acoustic properties including arrival angle, channel delay and pulse structure to distinguish sources. We use role 2 provisionally on each tag. The other roles may pool callers. A nearby mark could be an echo or a competing whale. Timestamp screens cannot resolve unmarked echoes or verify direct paths. Arrival on the recipient tag removes the need to estimate the caller's emission time, but propagation, sensor processing, sample timing and audibility remain uncertain. A mark on the tag cannot establish perception.

Using the [two-tag check](../../SOURCES.md#pr14-opening-match) we found 273 opening pairs against two total in displaced bins. Both tags credited their wearer in 45. Removing the one forecast with a disputed start in its history (2095, prior row 2093) gave .25886 → .26440.

## Paired recordings can only check attribution here

Of the 337 primary windows, **eight** had a unique, clean role-1 partner on another tag. These are repeat views of the same openings. All eight were slow, so this subset cannot compare tempos.

| Date | Fast openings | Slow openings | Roll changes ≥10° after slow openings |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 0 | 7 | 2/7 |
| 2015-03-19 | 0 | 1 | 1/1 |

Pairs 3430/3525 (14.95°) and 1348/1499 (15.32°) were two of the three events. Pair 3417/3512 preceded just 3.22°.

## Next test

The [four-click rhythm study](https://github.com/DenisSergeevitch/whales2human/pull/32) asks about a change of rhythm and continuous roll on overlapping dates. A decisive test here needs new synchronized paired tags with independent caller assignments, resolved sound paths, both tempos within shared activity periods and wearers still steady before the cue. Neither the pooled difference nor the timing sensitivity establishes a message.
