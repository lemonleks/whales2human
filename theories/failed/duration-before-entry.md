# T-151 · How much of the next duration is available at onset?

**On three later dates, repeating the recipient's last duration beat
adding the other role's first three clicks to a model of local history.**
The update improved on that model by 2.8%, short of the required 5%.
It lost even to the history model when predicting only the wearer.
This is a forecast of the length of a marked series already starting.
It cannot predict whether or when the other whale will start.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the two are level on the later dates (.04541 against .04537), and with
the joined codas cut apart too the update is ahead (.04541 against
.03690). On the development dates it now saves 5.0% (6.4%). On the later
dates it saves 4.2% (2.9%), still short of 5%, and it still loses to
history for the wearer alone. Retired as before.

## A strong comparison that looks ahead

[@RenatBogdanov's analysis in #117](https://github.com/DenisSergeevitch/whales2human/pull/117#issuecomment-7889797599)
motivated this check. On [Assayag et al.'s retagged data](../../SOURCES.md#s19a-retagged-deployment)
the previous series can carry a lot of information relative to a
training mean. But **which parts could have arrived by the next start?**

We held out dates, using only the seven development views. Among
839 linked, adjacent cross-role pairs with an earlier history, the
pooled root mean squared error falls from 316 to 237 ms using the
previous series' duration and first two gaps. Squared error falls on
six dates. This checks a related comparison. The commenter held out
names or units, used a larger sample and considered more targets.

In **402/839** pairs the previous series A ended at or after B started.
In 42 it ended at or after B's *last* click. In 347 even A's third
click lacked a 100 ms lead. Full duration is a useful retrospective
description. It is unsafe to supply it at B's onset across these pairs.

## Forecast with only the opening

Start again from adjacent marked starts in the same recording,
switching between wearer and non-wearer within five seconds. At the
first click of B, conditional on knowing its role, predict time to its
last click. P is the last series of that local role. P must have started
within 30 s and finished at least 400 ms earlier. Require A's third
click by B minus 100 ms. Keep no further timing from A in the update.

**Last** repeats P's duration. **History** uses P's timing, recent
mean durations, activity, onset lags and wearer flag. **Update** adds
A's first and second gaps, with the same ridge estimator. Hold out each
development date, then train once on all seven to score the last three
dates. These recordings have been studied before. This is exploratory.
See the [plan and decision log](../../experiments/duration-before-entry-plan.md).
Errors are mean squared seconds, lower is better. Each date gets one
vote. Wins compare Update to History. There were no ties.

| Deployment | Starts | Wins | Last | History | Update |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014 106a | 18 | 12 | .239142 | .113258 | .113341 |
| 2014 114b | 18 | 4 | .001207 | .001626 | .002141 |
| 2014 119b | 5 | 3 | .201018 | .104998 | .094724 |
| 2015 061b | 293 | 146 | .042424 | .042437 | .042123 |
| 2015 078a | 47 | 23 | .077178 | .019785 | .018829 |
| 2015 085a | 113 | 53 | .060870 | .054358 | .054943 |
| 2015 090a | 60 | 30 | .014344 | .014429 | .013347 |
| **Development** | **554** | **271** | **.090883** | **.050127** | **.048493** |
| 2016 103a | 17 | 9 | .057453 | .074877 | .070869 |
| 2018 May 20 | 93 | 51 | .020951 | .020433 | .020194 |
| 2018 May 23 | 54 | 26 | .057822 | .051414 | .051532 |
| **Transfer** | **164** | **86** | **.045409** | **.048908** | **.047531** |

On [May 23, sheet 7](../../SOURCES.md#s04-may-recordings), row 25
lasted 437 ms. The opening at row 24 pushed a 750 ms forecast to
797 ms, further away. Row 23 alone predicted 502 ms. For row 28 the
update helped, moving 719 to 757 ms toward an observed 1,457 ms.

## What breaks the prediction?

- Both sets have the expected positive sum of gap coefficients. The
  transfer slopes are −.059 and +.291. The first gap alone need not
  point the same way. On exactly the same 554 and 164 cases, even
  hindsight using all three A features alone scored .051471 and
  .109647 against training means of .130825 and .180579.
- History savings are 3.26% and 2.81%. Dropping individual dates from
  scoring leaves savings of .000195 to .001921 and .000061 to .002123
  squared seconds. Dropping the largest development group, 061b,
  leaves .001855. Omitting the five 119b targets from training and
  scoring reduces development savings to .000182. Transfer with that
  fit gives .047925 → .046695. Removing the disputed May 23 sheet 8
  instead leaves 155 cases and .050220 → .048779, behind Last .046325.
- Wearer targets alone give .026569 → .026224 on 288 development
  starts and .037484 → .037962 on 73 transfers. Last scored .023420
  and .037296. On the other 91 transfers the update helped against
  History (.051165 → .047428), still behind Last (.043795).
- Rotating only the added opening within recording and B role moves
  535 and 156 targets. Add-one tails for matching or beating the
  actual alignment were .007 and .121. Some rotated openings could be
  too long for their new slots. A stricter check added after development
  swaps nearby openings only when either could fit, keeping A role too.
  On 444 development starts in 39 recordings, History / Update / swapped
  scored .054683 / .052520 / .052968. On 138 transfers in 14 recordings,
  .035945 / .036144 / .036380. Randomly swapping whole recordings' pairs
  gave tails .111 and .007. A good alignment relative to a scrambled
  one can still lose to leaving out the cue, as on those 138 starts.
  These controls use 999 draws and cannot make repeated starts independent.

## Coverage and limits

Use one [S19A](../../SOURCES.md#s19a-retagged-deployment) view per date.
Check both credits across tags for wearer calls of equal length ≥4
and gaps within 2 ms. Exclude both if disputed. The 57 unusable rows
on development include 37 such credits on 119b, nonpositive gaps and
a 54-click series exceeding the 40-gap table. In [S04](../../SOURCES.md#s04-may-recordings)
omit eight unassigned sheets and 140b_27, 327 rows, before this table.
Each recording contributes one initial start with no predecessor.

| Sequential filter | Development | Transfer |
| --- | ---: | ---: |
| Rows / recordings | 2,461 / 101 | 565 / 32 |
| Same side | 1,258 | 233 |
| Later than 5 s | 76 | 32 |
| Missing, short or old P | 76 | 20 |
| Invalid or disputed window | 20 | 0 |
| P too recent or continuing | 0 | 4 |
| Another mark within preceding 2 ms including ties | 19 | 0 |
| Remaining before opening guard | 911 | 244 |
| Opening unavailable | 357 | 80 |
| Scored | 554 | 164 |

Even after the guard, A finished at or after B's start on 57 and
22 cases, including 5 and 3 at or after B's end. Role and segmentation
are retrospective. The collision check and 100 ms lead at a recorder
cannot rule out echoes or establish arrival at the animal. Whale labels
are local. May combines all non-wearers. Shared repertoire, arousal,
unmarked calls and timing errors remain alternatives. No absent call
is scored as silence.

Retire this particular update. Test on independently localized animals
with a clock at the recipient and prospectively assigned starts. Related
[#152](https://github.com/DenisSergeevitch/whales2human/pull/152)
uses three earlier openings and predicts click counts on overlapping dates.
[T-88](third-click.md) forecasts the third click after B’s second.
[Replay](../../experiments/README.md#duration-at-onset) ·
[PR #151](https://github.com/DenisSergeevitch/whales2human/pull/151)

## Can the choice of ending rescue the forecast?

**No, for the two annotations and fixed development forecasts.**
[@aumkara’s #1234](https://github.com/DenisSergeevitch/whales2human/pull/1234)
[matched all 554 targets](../../experiments/duration-boundaries.md)
to the same recorder in [S01](../../SOURCES.md#s01-dominica-dialogues).
Twelve marked durations differ from [S19A](../../SOURCES.md#s19a-retagged-deployment).
Giving each date equal weight, every one of the 4,096 ways to choose
an ending per target improves on history, but only by 0.84–4.36%.
Even the best falls short of 5%.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the best choice saves 6.7%, and half of the choices reach 5%. That does
not rescue the forecast, which fails on the later dates.

One target illustrates why the calculation holds history fixed.
The [extra 6.95 s interval](hidden-turns.md) on S01 line 3514 would
put the previous call’s end 2.375 s **after** the start on S19A
line 3610. The original forecast uses the shorter duration on line
3608 and passes the 400 ms check. Rebuilding eligibility or fitting
new models could change the bound. The transfer result stands.
