# Can the other voice predict a return to the wearer's old timing pattern?

T-927 · [#927](https://github.com/DenisSergeevitch/whales2human/pull/927)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory
· [Plan](https://github.com/weals-theater/whales2human/commit/99e52ff55016ef6a3dda60f7e5900030412b7e0e)
· [Replay](../../experiments/README.md#return-phase-geometry)

**Retire both forecasts.** To predict how much closer a returning
click lands to the previous pattern than to evenly spaced marks,
predicting zero beat adding the other role's rhythm on 99 triples.
For every prior pattern here, zero was also the median advantage
under uniform return phase. The observed phases need not be uniform.

## What was known before testing?

In the [screen](https://github.com/weals-theater/whales2human/tree/2beea40283300f26c66f5a4e56bb58bf506a011c/experiments/forecast-probes/passages)
two forecasts reduced absolute error on 81 triples, each beating
history after omitting any one day's scores. The training median
beat both. We knew the [T-922](https://github.com/DenisSergeevitch/whales2human/pull/922)
coverage of the same archives. This follow-up tests the apparent
gains on all receivers against a prediction from the previous
pattern alone. Multiple views give no independent replication.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project. P and B have the same known wearer.
The intervening A has local role 2 and no individual assignment.
At A end condition on B starting at least 50 ms later. Require
consecutive distinct annotated starts in one REC, each onset gap
at most 30 s, P ending before A starts and at least three clicks per
series with valid gaps, the first two at least 10 ms. Veto a same-day
competing wearer credit on another tag of equal length differing
by less than 2 ms in every gap. As in T-922, 378 sequences with
a usable A give 374 after timing quality, 364 after the veto, and
99 after the separation rules. There is no pulse gate here.

The original one-tag selection gives 81 triples over 12 dates.
The other tags give 18 on five of those dates, 12 from 1 April 2015.
The combined 99 triples use 261 distinct rows. For a separate view of
additional tags require two such cases that day, dropping one each on
16 and 29 April 2014. Train those forecasts on all other dates.

## What does geometry alone predict?

Set zero at the last click of P. Repeat the first two gaps of P,
or separately repeat all its gaps. For n positive gaps of total
length D and mean U, compare the template with a grid of period U.
Let Y be distance to the nearest regular mark minus distance to
the nearest template mark, divided by U. Use B's onset for both
distances. A positive Y favors the template. A has no role in
setting these clocks or Y. The cues are

- **Pair.** Negative absolute difference in how A and P divide
  the time between their first and third clicks at click two.
- **Full.** Normalize each series to unit span. For each interior
  click of A find the closest interior click of P. Use the negative
  mean absolute distance across A's interior clicks.

Under a phase drawn uniformly over one period, distance to the
nearer endpoint of a gap of length g traces a triangle of area
g²/4. Summing over all gaps and dividing by D gives the expected
distance. Writing CV for the population standard deviation of the
gaps divided by U,

```text
E[Y] = (n U² − sum(g²)) / (4 D U) = −CV² / 4.
```

The mean is zero exactly when all gaps are equal, making the two
grids coincide. Variable gaps make a random point more likely to
fall in a long gap. Under **absolute** loss the appropriate forecast
is a median, which can be zero even when the mean is strictly negative.

For a pair, reflect time if necessary so the interior template mark
is at x less than U. Both grids share 0 and 2U. The template wins
between x/2 and (x+U)/2, of length U/2. The regular grid wins from
(x+U)/2 to 3U/2. Elsewhere they tie up to boundaries of zero measure.
Thus for any unequal positive pair the chance of a strict template
win is 1/4, that of a loss is 1/4 + (U−x)/(4U), and the median is
zero. An equal pair always ties. All 99 observed pairs were unequal.

For longer patterns, split the period at each grid's marks and
midpoints. Y varies linearly on each piece. Flat pieces contribute
point mass and others contribute uniform mass on their image. Sum
these weights for the lower median and strict win probability. All
99 full patterns gave median zero, including 87 four-gap patterns.
This property does not hold universally. Gaps (1,1,1,97) give a
median of −22/25. The replay checks this example separately.

## What happened on held-out dates?

Use the [screen history and split](https://github.com/weals-theater/whales2human/blob/2beea40283300f26c66f5a4e56bb58bf506a011c/experiments/forecast-probes/passages/protocol.md)
including P and A timing, A's end phase on P grids and known
elapsed time. Fit ridge 10 with a free intercept and training
scaling. Hold out all tags for a date. Average absolute losses
within date, then equally over dates. The donor replaces only A's
shape by each other eligible A that day, averaging losses. Neither
cue changes under proportional scaling to the observed span.
This substitution is a specificity check using offline information.
In both tasks all 99 cues could change and varied on all 12 days.

| Task and sample | History | With A cue | Donor | Zero | History with geometry | Geometry plus cue |
|---|---:|---:|---:|---:|---:|---:|
| Pair, screen 81 | .062477 | .059503 | .063027 | .040443 | .050824 | .049906 |
| Pair, extra 16 | .041698 | .043645 | .045843 | .015780 | .048266 | .046796 |
| Pair, all 99 | .062423 | .062543 | .064697 | .038802 | .061559 | .061926 |
| Full, screen 81 | .196041 | .187744 | .186900 | .137949 | .217600 | .210317 |
| Full, extra 16 | .129049 | .131427 | .125266 | .139021 | .127911 | .130443 |
| Full, all 99 | .180870 | .179964 | .179427 | .131086 | .201466 | .201750 |

The training median, geometric median and fixed zero give the
same losses. The final two columns add geometric mean, median
and win fraction to both fits. On the additional tags alone the
full cue beat zero but lost to history and donors. The pair cue
beat donors on all tags by .002154 yet still lost to zero. Both
lost when added to history with geometry. Losing to any primary
rival suffices for retirement. The outcome is a difference of
distances, so a zero forecast expresses no preference between
grids. It does not forecast when B begins.

| Reference minus cue, 99 triples | Mean | 95% date interval | Omit one date | Days won by cue |
|---|---:|---:|---:|---:|
| Pair, history | −.000120 | −.004450 to +.003416 | −.000750 to +.001470 | 7/12 |
| Pair, zero | −.023742 | −.034659 to −.013064 | −.026684 to −.020534 | 2/12 |
| Full, history | +.000906 | −.002009 to +.004127 | −.000186 to +.001718 | 6/12 |
| Full, zero | −.048878 | −.071097 to −.029163 | −.053308 to −.041560 | 0/12 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this row stays
with every click listed once. Only with the joined codas cut apart too
the full pattern loses .0002 against history. Both forecasts stay
retired.

Intervals resample the 12 scored dates 9,999 times without refitting.
On S19A lines 2780–2782 (header included), 1 April 2015, the pair
grids tied and the cue lost .469986. On lines 232–234, 2 March
2015, the full pattern won by .058644 but the cue lost .311171
against .058644 for zero.

The pair template won on 22 of 99 triples with 53 ties. Its equal-date
win fraction was .213330 against .250000 for uniform phase. The full
template won on 41 with 20 ties, equal-date .400740 against .366741.
These are descriptive. Selection, missed clicks and boundary timing
can limit feasible phases. A need not have reached another animal
by the annotation cutoff. To study synchronization, use independently
assigned sources and fresh dates with a null that matches the window
in which B could have been observed.

Codex verified the geometry a second way by intersecting the two grids'
nearest-mark regions. It checked all outcomes, probability mass, means,
medians and win fractions, 775 small synthetic patterns and the uneven
example. A raw-unit solver with explicit donor forecasts agreed on
432 date losses to nine decimals. It shares selection and history.
