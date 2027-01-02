# T-553 | Later buzz minutes did not reliably predict fewer shallow readings

**Retire the fixed rule.** At 67 returns to the upper 10 m, shifting
the forecast according to the timing of buzz starts on another tag
helped 13 times and hurt 13 times. In 41 cases the adjustment was zero.
The best average forecast used only the returning whale's history.

This exploratory [plan](../../experiments/partner-buzz-order/plan.md)
uses the same four Norwegian pairs as the 2019 portion of
[#553](surface-budget.md). That study tested excess buzz counts.
[#5398](pursuit-timing-shallow-occupancy.md) considered the returning
whale's own pursuit timing. Here the question is whether the timing
on the other tag adds information at a fixed count of marked minutes.

## Test

At B's first shallow reading after reaching 100 m, predict how many of
the next 15 one-minute depth readings are at most 10 m, including any
returns. A supplies five complete minutes ending 30 to under 90 seconds
before issue. Mark each minute with a recorded buzz start. Relative
to the middle minute, move the prediction down a quarter reading for
each minute later per mark, up for earlier marks. The count model
already includes both tags' movement and recent marked counts.

From 121 candidate ascents, five lacked required depth or mask coverage
and 49 lacked eligible A history. Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
with 257 marks restored from [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
by [#2964](../../experiments/buzz-marks/README.md). Of these, 220
are baseline minutes. Fit on the other three pairs each time.
Mean absolute error is in readings. Positive gain favors timing.

| Pair held out | Scored | Nonzero | Own B | Both with count | Add timing | Gain |
|---|---:|---:|---:|---:|---:|---:|
| 241 | 35 | 10 | 1.8410 | 1.7304 | 1.7433 | -.0129 |
| 244/245 | 9 | 6 | 2.0781 | 2.3048 | 2.1937 | +.1111 |
| 255 | 15 | 7 | 1.3697 | 1.5923 | 1.6923 | -.1000 |
| 259 | 8 | 3 | .5803 | .9330 | .8593 | +.0738 |
| Equal pairs | 67 | 26 | 1.4673 | 1.6401 | 1.6221 | +.0180 |

The adjustment could save at most .2088 readings on average given its
size. All four pairs met the minimum of three informative cases.
Timing beat reversing the sequence (1.6934), averaging the error of
every count-preserving placement (1.6547) and the training mean (1.8882).
It missed the required .05 improvement, won on two pairs instead of
three and lost on 241, the pair with prior proximity evidence in #553.

A late pattern with contrast +3 lowered the forecast for 244a at minute
1574 from 12.05 to 11.30 against eight shallow readings. The same
contrast for 255b at minute 281 lowered 10.35 to 9.60 against thirteen.
These two adjustments had equal magnitude and opposite consequences.

## Dependence on the sample

* Omitting each pair from scoring gave gains from -.0131 to +.0573.
  Removing 244/245 or 259 reversed the sign. Only four deployment
  groups support this comparison. Multiple ascents share histories.
* With the original flags, gain was .0265 (23 nonzero of 67).
  Dropping suspect dives gave .0714 (19 of 55), with a loss on 241.
  Dropping changes training and eligibility as well as which labels
  remain. The larger gain alone cannot establish a timing effect.
* Removing overlapping outcome windows and refitting gave the most
  favorable gain, .0822 on 47 ascents. Own history still won 1.6513
  against 1.7773. Moving A one minute earlier gave .0329 on 66 ascents.

Wearer annotations assign buzz starts. Minute bins cannot resolve
competing clicks, echoes or direct arrivals, and a time guard cannot
verify hearing. B was already ascending. Recovery and a shared dive
cycle could explain the results. Count-preserving placements also
break timing relative to movement. These tests cannot exclude a
response or establish continuous time at the surface.

Next record synchronized arrivals on new pairs and compare similar
recoveries with equal recent buzz counts but different verified arrival
times. [Replay and credit](../../experiments/partner-buzz-order/README.md)
and [all panels](../../experiments/partner-buzz-order/results.txt).
