# Did feeding clicks mark a depth where another whale would hunt?

T-273 · @Waland2 with OpenAI Codex · [#273](https://github.com/DenisSergeevitch/whales2human/pull/273)
· [Plan](../../experiments/buzz-locality-plan.md) · [Replay](../../experiments/README.md#feeding-depth-and-the-next-buzz)

**The minute-by-minute forecast failed.** Across the test minutes,
the second whale started a buzz more often when it was closer in depth
to the first whale's earlier buzzes (25.9% vs 11.5%). Its own history
gave a better forecast on average. On **all four pairs**, hiding the
order of the first whale's marks inside short blocks while keeping
their counts improved the two-whale forecast.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):* with the [missing feeding marks put back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds) from the field team's plots the two-whale forecast is 0.3% better than the second whale's own history, where 1% is asked. Hiding the order helps on three pairs, not four. With the affected dives left out own history wins again. The forecast still fails.

A buzz here means a rapid increase in click rate associated with a
possible prey capture attempt. We predict a marked start, with no
information on success. These are foraging sounds. The test leaves
the [social coda question](../current/shared-rhythm.md) open.

## What the forecaster knows

At the start of a minute, whale B is at least 100 m deep and has had
no marked start for two minutes. Will its tag register a new start
in the next 60 seconds? Take 20 earlier minutes from a different
wearer A. A's last minute ended 66.2–113.8 s before the forecast in
the test pairs. Require at least one minute with a start and one
without. Multiple starts in a minute count once.

For each minute on A, compare its **starting depth** with B's current
depth. Score proximity as 1 at the same depth, ½ at 100 m difference
and ⅕ at 200 m. Subtract mean proximity in A's unmarked minutes from
that in A's marked minutes. Call the difference *C*. A positive value
favors a new B start. This compares a whale's feeding depths with
other depths it actually visited, extending the [recent activity](shared-foraging.md),
[delay](https://github.com/DenisSergeevitch/whales2human/pull/160)
and [movement](https://github.com/DenisSergeevitch/whales2human/pull/163)
tests on overlapping records.

1. **B alone** uses depth, recent vertical motion, fluke strokes and
   prior starts over ten minutes.
2. **Context** also knows A's depth, motion, strokes, last start flag
   and the fraction marked and mean proximity in each five-minute block.
3. **Cue** multiplies context odds by 2 raised to the power *C*.
   For example, a contrast of ½ changes 1:4 odds to about 1:2.83.

Fit the first two forecasts by [penalized logistic regression](../../experiments/buzz_locality.py)
on earlier groups only. The multiplier was fixed before scoring.
Use mean negative log probability of the observed outcome in natural
units, averaging minutes within each experiment, then experiments
equally. Smaller is better. Keep both directions and overnight
recordings together.

## What happened on the four test pairs

In [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
the raw fractions were **89/343 (25.9%)** with positive *C* and
**57/494 (11.5%)** with negative *C*. The split was uneven across
experiments. On the September 1–2 pair it ran the other way.

| 2019 deployment | B starts if C > 0 | B starts if C < 0 | B alone | Context | Cue | Deepest first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 52/143 | 33/248 | .453824 | .445475 | .438208 | .436537 |
| Sep 1–2 · 244a/245a | 8/77 | 9/72 | .327473 | .362464 | .360649 | .362351 |
| Sep 12 · 255b/c | 11/95 | 10/123 | .350624 | .344421 | .352248 | .367653 |
| Sep 16 · 259a/b | 18/28 | 5/51 | .436236 | .449331 | .435031 | .439497 |
| Equal experiments | | | **.392039** | **.400423** | **.396534** | **.401509** |

All four had ≥50 forecasts, ≥5 starts and both signs of *C*. Compared
with context, the update helped 526 minutes and hurt 311.
It beat context on three pairs and beat assigning the same
number of marks to A's deepest minutes overall. But it saved **0.97%**
against context and **lost 1.15%** against B alone. The
[plan](https://github.com/Waland2/whales2human/commit/9b16dff04b36e80221d729218d12478715123091)
required at least 1% improvement over both. Even choosing the best
nonnegative multiplier on *C* in log odds after seeing the answers
gave .395621 at weight 1.221, still behind B. Squared probability error
as a later check gave the same ordering (.121286, .123081, .122388).

Dropping each pair in table order left savings over context of
.002763, .004580, .007794 and **.000418**. The shortest pair accounts
for much of the average gain. These are four experiments, with reused
histories and correlated outcomes. Treating 837 forecasts as separate
encounters would give spurious precision.

**Check the misses.** Use one-based positions in the original 2019
`mtab`. At 241a row 328, two marked minutes on 241b among rows
1643–1662 gave *C* = .838. The forecast rose from .431 to .575 and
no start was marked. At 255b row 14311 it fell from .277 to .216
after 255c rows 15296–15315, yet a start followed. Conversely at 241b
row 2427 one mark on 241a among rows 1069–1088 raised the forecast
from .145 to .237 and a start followed.

## Why shifting marks gave two answers

We rotated A's marks relative to its depth path, keeping the context
forecast fixed. Each experiment used one shared offset for every
window and both directions. We enumerated all 20⁴ combinations,
including the actual alignment.

| What the shift preserves | Rotations as good as the cue | Middle 95% of losses |
| --- | ---: | ---: |
| Sequence around the 20-minute circle and total marked | 4,002/160,000 (2.5%) | .396533–.405067 |
| Counts in each five-minute block and last flag | 152,179/160,000 (95.1%) | .393152–.396725 |

The first comparison often moves marks between busy and quiet blocks,
contradicting activity summaries the baseline already knows. In the
[second comparison](https://github.com/Waland2/whales2human/commit/157337bee3f58763113b2ebdff3229037d88b8e0),
added after development and **before** testing 2019, rotate within blocks
of 5, 5, 5, 4 and 1 minutes. This fixes the latest flag. It can break
runs at block edges. Both controls operate inside each rolling window
and need not define a consistent replacement timeline across windows.
The ranks describe these shifts only.

### What information did the blocks keep?

[After seeing the reversal](https://github.com/Waland2/whales2human/commit/123ac17c94b05b00f0a8b48caee5d40f211b445a),
we replaced each start flag with its block's marked fraction. For
example, two marked minutes among five give each minute weight 0.4
toward the marked mean and 0.6 toward the unmarked mean. This produces
the average contrast across the local shifts, *M*. It uses only the
path, block counts and last flag. We average contrasts before scoring.

| Pair | Context plus M | Context plus C | Loss slope at zero extra timing weight |
| --- | ---: | ---: | ---: |
| 241 | .437521 | .438208 | +.000538 |
| 244/245 | .360052 | .360649 | +.000785 |
| 255 | .351092 | .352248 | +.001063 |
| 259 | .431339 | .435031 | +.005132 |
| Equal experiments | **.395001** | **.396534** | **+.001879** |

Start with context log odds plus log(2) × *M*. Give the remaining
minute information *C − M* any weight ≥0. At zero the slope of log
loss is the average of (forecast probability − outcome) × (*C − M*).
Log loss is convex in this weight. All four slopes are positive, so
**no positive weight improves this particular forecast on any pair**.
Seven of eight individual directions also preferred *M*. For recipient
255c the exact marks won (.374510 vs .376498 on 68 minutes).

- Taking one forecast per direction and then waiting at least 20
  minutes before taking another retained 29 starts in 122 forecasts.
  *M* still beat *C* (.397494 vs .400139).
- Adding the cue directly to B alone after seeing the results **did**
  improve on B in 2019 (.387538 vs .392039). The block average did
  better (.386307). On the earlier groups both lost (.466530 and
  .466555 vs .465391). The broader association merits a fresh test.

## Earlier groups and sensitivity checks

For [Isojunno, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
we held out each deployment group in turn. In the 2005 trio B = a,
b, c used A = b, c, a respectively, so no B minute counted twice.
The raw split was much smaller here, 44/296 (14.9%) with positive *C*
against 52/364 (14.3%) with negative *C*. The cue lost on all three.
Of 8,000 rotations, 7,563 whole-window and
5,254 within blocks did as well. We then trained once on all 660
minutes for 2019.

| Deployment | Starts / minutes | B alone | Context | Cue |
| --- | ---: | ---: | ---: | ---: |
| 2005 Jul 18 · 199 | 46/360 | .343248 | .343288 | .350120 |
| 2017 Jul 1 · 182 | 30/146 | .509865 | .502040 | .504997 |
| 2017 Jul 5 · 186 | 20/154 | .543062 | .559390 | .559616 |
| Equal experiments | 96/660 | .465391 | .468239 | .471577 |

| Planned change on 2019 | Starts / minutes | B alone | Context | Cue |
| --- | ---: | ---: | ---: | ---: |
| Five prior minutes without a start | 65/573 | .343552 | .348918 | .343122 |
| Use A's depth at minute end for the cue | 146/837 | .392039 | .400423 | .395788 |
| A history one minute earlier | 144/839 | .374870 | .382317 | .381054 |

The five-minute screen gave a small win against B but left only 39
forecasts on 259. Dropping that pair turned its gain over context into
a loss of .002441. None of the three checks cleared both error targets.

## Coverage, verification and limits

| Sequential exclusions | Development | 2019 |
| --- | ---: | ---: |
| B rows on listed tags | 6,895 | 8,774 |
| Outside the source baseline | 1,985 | 1,669 |
| Missing or shallow B depth | 2,216 | 2,390 |
| Incomplete B history | 373 | 182 |
| Recent B start | 897 | 2,490 |
| Incomplete or misaligned A history | 508 | 994 |
| All or no A minutes marked | 256 | 212 |
| Missing B outcome among remaining | 0 | 0 |
| Scored | 660 | 837 |

These windows used 473 and 1,015 distinct marked A minutes respectively.
We rely on the teams' separate tagged wearers, recording clocks and
audio annotations. [Table 1](../../SOURCES.md#s160w-norway-2019-paired-tags)
identifies the test deployments. We exclude duplicate wearers per
[#164](https://github.com/DenisSergeevitch/whales2human/pull/164)
and the depth failure on 255d. The archive supplies no individual
click paths here to check echoes, competing animals or actual arrival.
A zero means no recorded start. An earlier pursuit could continue.
The minute depth can differ from depth at the click. Shared prey,
dive phase, disturbance and unknown horizontal distance remain.

Codex planned and implemented the analysis. A second calculation on
the same files read the raw R vectors, joined integer tenths of seconds
by timestamp, fit the penalized score equations with a least-squares
solver and formed *M* directly from block fractions. It matched all
1,497 primary assignments, both rotation counts in each sample and
the printed probabilities and gains within 2 × 10⁻¹⁰. This checks
arithmetic on known deployments, without adding new encounters.

**Next test.** Freeze the block comparison on new synchronized pairs.
Measure prey depth and which of A's buzzes arrive at B. Within similar
dive phases, compare received and unreceived buzzes at similar depths,
with B's movement and ongoing pursuits tracked before arrival.
