# Plan: six pairs of opposite predictions from other sciences

Written on 1 January 2027, before any of the six measures was computed. Owner @gulldan, with a Claude Code agent (it chose the pairs, wrote the rules and the program).

**Why.** No forecast of a listener has held, and most simple ideas about the calls have been tried here. Other sciences have laws that make a clear prediction for a whale, and for each such law a second field predicts the opposite. We took the pairs that nobody here has scored. Each pair has one measure with a sign. Whichever way the number falls, one of the two readings is retired.

**What was seen before this plan.** The program printed how many cases qualify for each pair, and nothing else ([`score.py count`](score.py)): 1,226 calls for pair 1, 404 for pair 2 (287 overlapped, 117 cleanly answered), 1,296 for pair 3, **4 dives for pair 4**, 2,534 pairs of whales on 36 days for pair 5 and 139 tags for pair 6. So pair 4 will give no verdict. It stays here so that nobody tries it again on these tags. The self-check of the program ran on made-up numbers only.

**Every recording here has been read by many earlier pages.** The rules come from outside and are fixed below, but a win is a lead to repeat on new recordings. It is not a discovery and it moves no check of the progress bar.

## What we left out, because it is already on record

| Idea | Where it was scored |
| --- | --- |
| The last call of a bout is slower (final lengthening of speech) | [T-2680](../../theories/failed/coda-bout-tempo-drift.md), [T-1607](../../theories/failed/last-word.md) |
| The answer drifts toward the partner's tempo (accommodation) | [T-473](../../theories/failed/rubato-pull.md), [T-250](../../theories/failed/change-following.md) |
| The voice changes with depth | [T-1671](../../theories/current/cold-head.md) |
| A bigger whale calls more slowly | [T-4197](../../theories/failed/s19a-ipi-vs-coda-duration.md), [T-1646](../../theories/failed/size-pace.md) |
| Moon, night, tide | [T-1365](../../theories/failed/moon.md), [T-2854](../../theories/failed/moonrise.md), [twilight](../twilight/plan.md) |
| After a neighbour's catch the whale comes closer or leaves | [T-4258](../../theories/failed/turn-to-hunter.md), [T-2061](../../theories/failed/towards-buzz.md) |
| Calves babble | [T-1183](../../theories/current/juvenile-support.md), [T-1188](../../theories/current/rhythm-maturation.md) |
| Spread of a gap grows with its length (Weber) | [T-1427](../../theories/current/weber.md), [T-1842](../../theories/current/hunt-weber.md) |
| Types follow each other in one direction only | [T-3592](../../theories/failed/coda-transition-irreversibility.md) |
| A call raises the chance of an answer; a third voice makes a whale yield | [T-465](../../theories/current/own-cycle.md), [T-3047](../../theories/current/third-entry.md), [T-416](../../theories/current/chorus-join.md) |
| The one who started first keeps starting first | [T02](../../theories/failed/sustained-lead.md) |
| A pause before or after an unexpected type | [T-615](../../theories/failed/lag-switch.md), [T-4568](../../theories/failed/coda-type-novelty-timing.md) |
| More repeats in ship noise; louder in noise | [T02](../../theories/current/noise-repeats.md), [T-2743](../../theories/failed/s299r-lombard-click-level.md). The rate of calls in noise cannot be counted: the noise is marked only where a call stands |
| The list of types stays open or closes | the 35 types of the Dominica table are fixed by its authors, so the count closes by construction; see [T-2048](../../theories/failed/rareform-effort.md) |
| Calls when whales are apart or together | no open table gives the distance between calling whales |

## Rules for all pairs

- **Calls.** Source [S19A](../../SOURCES.md#s19a-retagged-deployment), the retagged Dominica table of 2014 to 2016, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 rows, 23 tags. A call begins at `TsTo` and lasts `Duration`. The wearer's calls have `Focal` 1.0, those of other whales 0.0, the rest have an unknown owner. Clicks of a call: its start plus the running sum of its listed gaps.
- **Left out**, as in [way-down](../way-down/score.py): rows of sw106a after 30,625 s, when the tag had come off. A wearer's call that two tags of one day both give to their own wearer gets an unknown owner: same number of clicks, every one of the first twelve gaps within 3 ms, and three or more such pairs agree within 3 s on the offset of the two tags.
- **Depth.** Source [S06](../../SOURCES.md#s06-depth-and-posture), version 2, field `p` at rate `fs`, read at `TsTo`. Where two files carry one tag, the first in the order of the file names.
- **Coverage.** Shallower than 1 m the table often lists nothing ([T-1487](../../theories/current/deaf-surface.md)). Pairs 1 and 2 count a moment only if the tag stayed deeper than 1 m through the whole time in which we look for the next call.
- **Day.** The three digits in the name of the tag (day of the year). Two tags of one day hear the same whales, so they are drawn together.
- **Uncertainty.** 4,000 draws of whole days with replacement, seed 1. The 95% interval, and a strict one of 99.17% (0.05 shared among six pairs).
- **Verdict.** *Decided*: the strict interval lies on one side of 0 and the number keeps its sign without the day that has most cases. *Lead*: only the 95% interval does. *Undecided*: the rest. *No verdict*: fewer cases or days than the pair asks for.
- Nothing is fitted, so there is no split into training and test days. Lines marked "without a vote" are printed and decide nothing.

## The pairs

### 1. Kinetics: does one call bring the next, or does a clock run?

Chemistry knows both. In an autocatalytic reaction the product speeds up its own making. In a reaction with a refractory step nothing happens until the stock is refilled. Human actions come in bursts ([Goh and Barabási 2008](https://doi.org/10.1209/0295-5075/81/48002) [S5520A](../../SOURCES.md#s5520a-bursts-and-memory)). The pages on the [whale's own cycle](../../theories/current/own-cycle.md) fitted this curve as a side term and never reported its shape.

- **Cases.** Every call of a wearer, if the tag stays deeper than 1 m for the 10 s after its start. The gap is the time to the start of the wearer's next call in that table, however late.
- **Measure.** The chance per second that the next call starts: −ln(1 − gaps in the span / gaps at least as long as its lower end) / length of the span. Its value for 6 to 10 s over that for 2 to 4 s, natural logarithm.
- **Plus:** clock, the chance rises with the silence. **Minus:** one call brings the next, the chance falls. A process without memory gives 0.
- **Needs** 200 cases and 8 days.
- **Rival.** A whale that sits in an exchange answers others, so the gaps also carry the rhythm of its partners. The measure describes the pattern. It says nothing about a cause.

### 2. Conversation: called over, does the whale repeat itself or fall silent?

When people talk at once, one of them drops out, or starts the turn again ([Schegloff, Jefferson and Sacks 1977](https://doi.org/10.2307/413107) [S5520B](../../SOURCES.md#s5520b-self-repair); [Schegloff 2000](https://doi.org/10.1017/S0047404500001019) [S5520C](../../SOURCES.md#s5520c-overlapping-talk)). Here the next call was scored only when it came ([T-643](../../theories/failed/overlap-phase-reset.md), [T-1806](../../theories/current/after-overlap.md)). Whether the whale falls silent was not asked.

- **Overlapped.** A wearer's call during which a call of another whale begins, after the wearer's start and before its end.
- **Cleanly answered.** A wearer's call that no call of another whale touches, and a call of another whale begins within 2 s after its end.
- **Left out.** The wearer began while another whale's call was still going. A call of unknown owner lies between 3 s before the start and 10 s after the end. The overlapping call has two or more clicks within 1 ms of clicks of the wearer's call, which may be one call entered twice ([T-2524](../../theories/current/second-voice.md)). The tag is not deeper than 1 m from the start to 10 s after the end.
- **Outcome.** The wearer starts another call within 10 s after the end.
- **Own earlier behaviour.** Cases are sorted by the number of the wearer's own calls that began in the 20 s before: 0, 1, 2, 3 or more. Within each group: share after an overlap less share after a clean answer. The groups are averaged with the number of overlapped cases as weight. A group that lacks one of the two kinds is dropped.
- **Plus:** repair, it calls again more often. **Minus:** it yields.
- **Needs** 80 cases and 8 days.
- **Rival.** Overlaps happen where many whales call densely, and there everybody keeps calling. The sorting by the whale's own earlier calls takes out part of this. A faint overlapping call is easier to miss under a loud one of the wearer, so the overlaps we see are the near and loud ones.
- **Without a vote:** the same with "starts a call of the same listed type".

### 3. Gas law: fewer clicks where the air is squeezed?

A whale clicks by pushing air through its nose. By Boyle's law that air has half its volume at 10 m and a tenth at 90 m. Economy predicts fewer clicks per call at depth. The opposite reading: deep whales are far apart and add clicks to be recognised. Length of the call at a fixed type was scored ([T-1339](../../theories/current/pressure-tempo.md)), the number of clicks was not.

- **Cases.** Every call of a wearer with a depth reading.
- **Measure.** Clicks in the call against log2(1 + depth / 10 m), both less their mean in that tag. Slope by least squares: clicks per doubling of the pressure.
- **Plus:** more clicks deeper. **Minus:** fewer.
- **Needs** 300 cases and 8 days.
- **Rival.** The type of call changes with the stage of the dive ([T-1947](../../theories/current/way-down.md)), and the stage goes with depth. This test cannot tell pressure from stage.
- **Without a vote:** seconds of the call instead of clicks.

### 4. Signs: is the last call before a dive as long as the dive?

In human languages the form of a word is mostly arbitrary, yet some signs are like what they mean: a longer form for a longer thing ([Perniss, Thompson and Vigliocco 2010](https://doi.org/10.3389/fpsyg.2010.00227) [S5520D](../../SOURCES.md#s5520d-iconicity)). [W02](../../discoveries/dive.md) looks at the first call below 10 m. The last call before leaving the surface was not scored.

- **Dive.** Depth goes above 30 m, reaches 300 m or more and comes back below 30 m within the record.
- **Case.** The wearer's last call that begins in the 5 minutes before the depth passes 30 m.
- **Measure.** Rank correlation of the length of that call with the time spent deeper than 30 m, all dives together.
- **Plus:** a longer call before a longer dive. **Minus:** a shorter one.
- **Needs** 15 dives and 6 days. **Only 4 qualify, so there will be no verdict.** The tags list few calls near the surface ([T-1487](../../theories/current/deaf-surface.md)).

### 5. Coupled clocks: at nearly the same pace, do two hunting whales lock or keep apart?

Two coupled oscillators of nearly the same rate pull each other into step ([Strogatz 2000](https://doi.org/10.1016/S0167-2789(00)00094-4) [S5520E](../../SOURCES.md#s5520e-coupled-oscillators)). Animals that sense by their own signal do the opposite: a weakly electric fish moves its rate away from a neighbour's ([Bullock, Hamstra and Scheich 1972](https://doi.org/10.1007/BF00696517) [S5520F](../../SOURCES.md#s5520f-electric-fish)), and bats shift their call ([Ulanovsky et al. 2004](https://doi.org/10.1098/rspb.2004.2750) [S5520G](../../SOURCES.md#s5520g-bat-frequencies); [Gillam, Ulanovsky and McCracken 2006](https://doi.org/10.1098/rspb.2006.0047) [S5520H](../../SOURCES.md#s5520h-bat-playback)). A neighbour that clicks at exactly one's own pace stands at a fixed delay after every own click, like an echo of a thing that is not there. Whales heard at once in the Gulf share a pace for about an hour ([T-2560](../../discoveries/pace-of-the-hour.md)). Nobody looked at the narrow zone of almost equal pace.

- **Tables.** [`minutes-*.csv.gz` and `pairs-*.csv`](../gulf-pace/) of T-2560 for Canyon 2018 (both tables), Canyon 2019 and Slope 2019, as at upstream commit `fdd0dd6103`. Sound: [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays). A reading is the interval between clicks of one followed whale every 30 s.
- **Pairs.** Two whales of one table heard together for 300 s or more at angles 0.04 or more apart in sine (`seconds`, `apart`).
- **Echo screen**, copied from [`pace.py`](../gulf-pace/pace.py): `repeats` at most 0.2 and `twin` not above 0.25. It removes one whale heard twice. It also removes two whales that click in step, so it works against "lock". Without it an echo looks like a lock.
- **Moment.** A reading of the first whale with a reading of the second within 15 s. Distance: difference of the logarithms of the two intervals.
- **Measure.** Of the moments nearer than 5%, the share nearer than 0.5%. The same share with the second whale read 5 and 10 minutes earlier and later (four shifts, pooled). At once less shifted.
- **Plus:** lock. **Minus:** avoid.
- **Which line votes.** For "lock" the line with the echo screen. For "avoid" the line without it. Each has the fault of its screen against it. If the two lines point opposite ways, the pair is undecided.
- **Day.** Date (UTC) of the first moment of the pair. **Needs** 15 days and 300 moments nearer than 5%.
- **Rival.** Something of the hour sets the pace of all whales near the array. The shifted readings keep that, since the shared pace lasts about an hour. A tracker that mixes the clicks of two whales would make them alike. The 0.04 between their angles guards against it.
- **Without a vote:** 0.2%, 1% and 2%.

### 6. Noise of physics: does the pace wander, or is it held?

Many signals of living things, speech and music among them, have as much slow change as fast change ("1/f", [Voss and Clarke 1975](https://doi.org/10.1038/258317a0) [S5520I](../../SOURCES.md#s5520i-noise-spectra)). The measure is detrended fluctuation analysis ([Peng et al. 1994](https://doi.org/10.1103/PhysRevE.49.1685) [S5520J](../../SOURCES.md#s5520j-detrended-fluctuation-analysis)). An exponent of 0.5 means no memory, 1 is the 1/f case, 1.5 a random walk. The [memory of call tempo](../../theories/failed/tempo-memory-decay.md) was scored for a few calls back. This scaling was not.

- **Clicks.** Source [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), `clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No row is copied here.
- **Runs.** Within a tag, consecutive intervals between clicks that all lie from 0.2 to 2.5 s. Runs of 128 intervals or more. A tag needs 1,000 intervals in such runs.
- **Measure.** Running sum of the intervals less the mean of the run, cut into windows of 4, 6, 8, 11, 16, 23 and 32 intervals from the start of the run. Mean squared distance from the straight line fitted in each window, over all windows of the tag. The exponent is the slope of half its logarithm against the logarithm of the window. Mean of the tags, less 1.
- **Yardstick.** The program gives 0.56 for made-up numbers without memory and 1.50 for a random walk.
- **Plus:** the pace wanders (above 1). **Minus:** it is held to a set point (below 1).
- **Day.** The name of the tag without its last letter. **Needs** 30 tags and 15 days.
- **Rival.** A whale closing on prey shortens its interval steadily. That alone gives a high exponent and no memory in any deeper sense. This pair describes the pace. It says nothing about calls or listeners.

## Commands

```sh
python3 -I experiments/opposites/score.py test
python3 -I experiments/opposites/score.py score S19A.csv S06_DIR S06_MORE_DIR clall.txt experiments/gulf-pace
```

NumPy 2.5.5, SciPy 1.18.1, Python 3.13. Expected output: [`results.txt`](results.txt), added with the score.

## Added on 2 January 2027, after the score

The [original plan](https://github.com/gulldan/whales2human/blob/26abd5914714de5e82e1dca0ed6b42704c249d8a/experiments/opposites/plan.md) is preserved at `26abd59147`. Source links S5520A–S5520J were added after review. The rules above are unchanged. The [result](../../theories/failed/opposites.md) lists what a review found afterwards. In short:

- The promise that one reading of every pair is retired was wrong for pairs 1, 3 and 6. Their measures could not tell the two readings apart.
- All recordings had been read before, so the whole battery is exploratory.
- Rules the program used and this plan does not state: the last call of a tag counts as a call with no next one (21 calls, pair 1 reads −0.33 without them). A depth reading of 0 m or less counts as 0 m (1 call). Readings with an interval of 0 and whales with fewer than two readings are left out of pair 5. Of a depth file that lies in both folders the first in the order of full paths is taken, and all 23 such files are the same.
- A "case" is a call in pairs 1 to 3, a dive in pair 4, a pair of whales in pair 5 and a tag in pair 6.
- [`score.py after`](score.py) prints the [lines added after the score](after.txt). They have no vote.
