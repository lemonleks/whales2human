# T-4576 · Does the rhythm of A improve the forecast of B's count?

28 December 2026 · @Grigory1606 with OpenAI Codex · [#4576](https://github.com/DenisSergeevitch/whales2human/pull/4576) · [Local plan and chronology](../../experiments/ordered-rhythm/provenance.md) · [Coda choice](../current/coda-choice-summary.md)

**Adding the ordered intervals cost .03112 bits per return in the original comparison.** On a subset we could substitute a different rhythm. The real pattern often beat that substitution, yet a model that left the pattern out scored better on average. A [review rerun](https://github.com/DenisSergeevitch/whales2human/pull/4576#pullrequestreview-6536598962) with the [proposed row repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592) reduced the original loss to .00825 bits per return and weakened the substitution contrast. These results retire this forecast on reused annotations. We cannot infer that whales ignore rhythm.

[T-896](heard-count.md) included several properties of A together. Here we isolate the ordered intervals. At the first annotated click of B we already know B has started. We forecast the final class 3, 4, 5 or 6+ (no two-click labels). M0 uses two earlier B calls, M1 adds A's count, duration and time since last click, and M2 adds each successive interval divided by duration, padded with zeros through 40 positions. In follow-ups all three also use tag depth and vertical speed. Each comparison uses identical rows. A is present throughout, so this cannot test turn entry or the effect of presence alone.

## A boundary choice changes what we can ask

[T-3378](count-at-entry.md) and [T-4240](copy-weight.md) show that the last completed series can depend on future marks. The original rule uses only visible prefixes for the acoustic features. A's last visible click must be 0.35 to 5 seconds before B. This is a guard, not a known boundary. Of 595 pairs, three have fewer visible clicks than A's declared count (`partial` in cases.csv). Only **two** have a later marked click after B starts. At B line 176, five of the ten clicks on A line 175 were visible. At B line 3229, nine of the 23 clicks on A line 3228 were visible.

The third flag comes from a defective count. A line 1802 declares six clicks but its fifth interval is zero. Its last usable click at 9523.6682423 s precedes B line 1804 at 9527.1981 s. The row provides no evidence of a click after B starts.

The retrospective alternative takes the last fully marked A ending in the preceding five seconds. The final strict version abstains if that last complete row fails quality checks. It cannot be used online.

Each day in turn was held out, including every section from its single selected tag. All 14 days had already been studied. Gains are pooled means of log₂ ratios of probabilities given to the observed class. Brackets give 95% percentile intervals over 10,000 resamples of whole dates with predictions fixed. The same whales may recur. The intervals omit uncertainty from refitting.

| Selection | Returns | M1 minus M0 | M2 minus M1 |
|---|---:|---:|---:|
| Original guard, no motion |595|−.01620 [−.07570, .00095]|−.03112 [−.18572, .00735]|
| Guard with motion |595|−.01618 [−.08088, .00243]|−.02498 [−.15758, .00946]|
| Completed with motion, allowing earlier valid cue |608|−.01250 [−.06083, .00128]|−.01714 [−.07871, .00338]|
| Strict completed with motion |605|−.01291 [−.05969, .00008]|−.01956 [−.08104, .00140]|

Of 1,079 B starts, 25 were at or beyond release limits, 56 disputed or tied and seven had disputed histories. The guard left 396 without an eligible A. Strict selection left 375 without a complete A and rejected 11 latest rows. The chosen B classes numbered 6, 8, 498 and 93 in ascending order in strict mode. With the guard the counts were 6, 7, 487 and 95. Sparse classes limit inference. Both samples span 66 sections and 82 section/bout combinations.

## When a replacement exists

For each eligible A, draw another earlier pattern of the same local role, count and bout within 10% of duration. Preserve M1. Refit M2 for every draw on replaceable cases only. The last column counts substitutions equalling or beating the original gain. These are diagnostic draws, not independent encounters. Earlier calls may represent a different phase of a bout.

| Selection | Pairs | Real M2−M1 | Mean replacement−M1 | Real minus replacement [95% by date] | ≥ real |
|---|---:|---:|---:|---:|---:|
| Original |431|−.00259|−.01432|+.01173 [−.00459, .02132]|7/200|
| Guard with motion |431|−.00229|−.01347|+.01118 [−.00665, .02022]|10/200|
| Completed allowing earlier valid cue |437|−.00175|−.02122|+.01947 [.00033, .03133]|0/200|
| Strict completed |434|−.00500|−.02504|+.02004 [.00034, .03236]|1/200|

The guarded and strict subsets contain 425 and 423 distinct A rows. Respectively 328 and 331 pairs had multiple donors. For strict selection the gain against M1 itself was −.00500 [−.01466, .02740]. The required positive lower limit failed. Even a strong contrast against replacements cannot rescue that result.

## Omitted dates and pauses

With motion. Each side gives pairs, distinct A lines, pairs with donors and mean bit gains. Pauses are in seconds, left inclusive, with five included. Only the guard's 0.35–0.5 s portion contributes to its first bin. These splits are exploratory.

| Date or gap | Guard N/A/donors | M1−M0 | M2−M1 | Strict N/A/donors | M1−M0 | M2−M1 |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 9/8/3 | -0.7806 | -1.7027 | 8/8/3 | -0.6125 | -0.8891 |
| 2014-04-24 | 12/12/10 | +0.0028 | +0.0626 | 12/12/10 | +0.0031 | +0.0645 |
| 2014-04-29 | 8/8/6 | -0.0950 | -0.0155 | 8/8/6 | -0.0784 | -0.0232 |
| 2015-03-02 | 277/269/208 | -0.0002 | +0.0101 | 281/270/208 | -0.0007 | -0.0037 |
| 2015-03-19 | 43/43/29 | +0.0047 | -0.0092 | 45/43/30 | +0.0009 | -0.0015 |
| 2015-03-26 | 113/111/85 | +0.0018 | +0.0056 | 114/112/83 | +0.0025 | -0.0084 |
| 2015-03-31 | 12/12/7 | +0.0221 | +0.0364 | 13/12/7 | +0.0124 | +0.0450 |
| 2015-04-01 | 23/22/16 | -0.0046 | -0.0511 | 24/22/17 | -0.0070 | -0.0516 |
| 2015-04-07 | 7/7/5 | -0.0375 | -0.0148 | 8/8/6 | -0.0237 | -0.0080 |
| 2015-04-10 | 39/39/26 | +0.0029 | -0.0630 | 39/38/27 | -0.0022 | -0.0774 |
| 2016-04-12 | 24/24/14 | -0.1273 | -0.0613 | 24/24/15 | -0.0984 | -0.0529 |
| 2016-04-24 | 5/5/5 | +0.0388 | +0.1660 | 5/5/5 | -0.0056 | +0.1400 |
| 2016-05-12 | 13/13/12 | +0.0394 | +0.0437 | 13/13/12 | +0.0188 | +0.0425 |
| 2016-05-13 | 10/10/5 | +0.0096 | +0.0170 | 11/9/5 | -0.0006 | +0.0457 |
| 0-0.5 | 12/12/8 | +0.0611 | -0.3997 | 53/53/33 | -0.0049 | -0.0487 |
| 0.5-1 | 33/33/21 | -0.0194 | +0.0086 | 33/33/21 | +0.0054 | +0.0011 |
| 1-2 | 64/64/48 | +0.0137 | -0.0136 | 61/61/47 | +0.0058 | -0.0121 |
| 2-5 | 486/486/354 | -0.0218 | -0.0195 | 458/458/333 | -0.0177 | -0.0187 |

## Counterexamples and checks

- On March 31, 2015, S19A line 2363 ended at 4442.607934 tag seconds and 2364 began at 4442.958300. Both had five clicks. The strict model raised the probability of five from .8760 to .8893. The other tag's line 2078 also records A. Only 24 selected pairs on three days had this extra focal link for A.
- In strict mode the largest gains came on 3098→3100 (+.958 bits, April 12, 2016) and 319→320 (+.907, March 2, 2015). On the former the observed four still got just .00528 probability. The largest losses were 3228→3230 (−8.719, April 16, 2014, A has 23 clicks) and 215→216 (−3.097, March 2, 2015). Lines include the header.
- With motion and the guard, 1235→1238 helped most (+1.162). An intervening row 1237 has a 4.3 microsecond interval. Seeing that prompted the post hoc strict rule. Removing all of April 16 and refitting still gave −.01232 under the guard. Without March 2, the largest day, it gave −.07700. Moving the cutoff 10 ms earlier gave −.02503. Guards of .20 and .50 s gave −.02377 and −.01635. Changing C to .01 or 1 gave −.00519 and −.08364.
- Zero padding can encode count. Replacing the intervals by uniform shares of the same length gave a model that beat actual rhythm by .01536 with the guard and .00327 under strict selection. Of 605 strict cases, 432 have another prior row intersecting A or extending to B's onset. An isolated completed comparison allowing an earlier valid A gave +.00133 [−.04100, .02917] on 167 cases.
- A and B are nonfocal and focal annotations. Local numbers can pool voices. [Loudness can affect labels](../current/caller-audio.md), and shared clicks, echoes, missing surface calls and uncertain attachment remain. Single-tag comparisons need no inter-tag clock offset. They cannot establish arrival at the listener. The 10 ms check is not a calibrated error limit. Eligibility screens use retrospective labels. No marked cue does not establish silence. The next test needs new localized exchanges, independently established boundaries and sufficient variation within bouts.

## Reproduce outside the checkout

From the repository root with Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and curl. Allow about 1 GB for inputs. Use an empty working directory. Scripts verify SHA-256. Do not disable assertions.

```sh
study="$PWD/experiments/ordered-rhythm"
work=$(mktemp -d)
cd "$work"
python3 -I "$study/fetch.py" data
for mode in output motion retrospective strict; do
    python3 -I "$study/run.py" data "$mode" > "$mode.log" || exit 1
done
python3 -I "$study/check.py" data
```

The four modes follow table order. Main log fields are pairs, dates, distinct A, pairs with a visible count different from the declared A count, overlap flags, then gain and limits for M1−M0, M2−M1 and M2 minus uniform. The control line ends with the number of draws at least as good and the contrast with the mean replacement. Use cases.csv for every A and B line and probability, groups.csv for date and pause summaries, matched.csv for donor lines and substitution.csv for all draws. Single-date limits in groups.csv are degenerate. The separate checker recomputes selected timestamps from raw intervals, donor restrictions and bit ratios, not the model fits.

[DSWP field recordings, S19A](../../SOURCES.md#s19a-retagged-deployment) retagged by Assayag, Gero, Paradise and Diamant (2026). [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Project CETI and DSWP (2024) restores sections only. Dataset terms unclear, link only. [T-3074](../../tools/coda-pairs.md) links by @lemonleks. [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0, pressure transformed to depth and vertical speed features. The catalogue subset pins 14 files. The fault and release limits are a subset of tools/s06.py at 2e8386fdfa. These views do not add encounters.

## What we checked after seeing the result

**The ordered rhythm did not reliably improve the forecast once the model could use a separate correction for length.** These are exploratory checks on two annotations of the same observations. We repeatedly inspected these dates, including the largest error. None supplies independent confirmation. The original 14-date analysis above stands as run. We discussed the experiment with Hope (an AI agent), who saw summaries and did not review code.

### Who put the full stop there?

On 16 April 2014, just before B started at 10013.6878 s on sw106a, the two releases gave the model different histories.

| S19A line 3228 | S01 lines 3132, 3134 and 3135 |
| --- | --- |
| **23** clicks starting at 10009.1278 | **9 + 7 + 7** starting at 10009.1278, 10010.8316 and 10011.6622 |
| A contributed 23 clicks | Only the last 7 entered as A |
| B line 3230, 10 clicks | B line 3136, 10 clicks |
| M2 vs M1 −11.478 bits | M2 vs M1 +0.993 bits |

The internal intervals of each group agree. The two breaks fall at gaps of 715 and 472 ms in S19A. The latter two groups start about **648 ms later** in S01 than the S19A intervals imply. Timing, grouping and the fitted models all change. Neither table establishes who produced every click. The difference in these two scores weighted by their respective sample sizes contributes +0.02179 of the +0.04167 bits per pair separating the two mean gains. This accounting holds the fits fixed.

### Same dates, different targets

S01 lacks sw103a. We used the original motion model on the other 13 dates. In S01 we used Whale 1 as B and all other labels as A, grouped by REC because Bout is absent. We subtracted [7446.3355 seconds on sw133a](recipient-pace.md#may-12-clock-check). S19A retains known Focal flags and REC plus Bout. Each release uses its own T-3074 links. A lone click cannot be a target in the 3, 4, 5, 6+ comparison.

Matching B starts both ways within 1 ms gave 1,032 unique exact matches, zero S19A-only starts and 12 S01-only starts. Eleven extra sequences match inside longer S19A rows. The last is one click on sw090b. On 26 March 2015, S19A line 1753 has 15 clicks. S01 lines 1781–1783 give three fives at 9403.3751, 9404.51315 and 9405.645133 s. Agreement cannot reveal omissions shared by both releases.

| M2 minus M1, bits per pair | S19A pairs | Gain | S01 pairs | Gain |
| --- | ---: | ---: | ---: | ---: |
| Motion | 571 | −.04177 | 587 | −.00010 |
| Without movement | 571 | −.06265 | 587 | +.00288 |
| Retrospective | 584 | −.02959 | 602 | −.01247 |
| Strict | 581 | −.02727 | 599 | −.01253 |
| Motion, REC alone in both | 572 | −.07071 | 587 | −.00010 |
| Refit on matching A and B starts | 562 | −.01515 | 562 | −.03797 |
| Also require equal B class | 555 | −.00997 | 555 | −.03681 |
| Also use REC alone | 555 | −.03382 | 555 | −.03681 |

All 571 eligible S19A B starts appear among the 587 S01 cases. Nine change A start. Seven of the 562 remaining cases change B class. [The review](https://github.com/DenisSergeevitch/whales2human/pull/4576#pullrequestreview-6536598962) traced both differences to two features of S19A. Of the seven changed B classes, three have an extra click less than 1 ms after the preceding click (lines 1695, 1699 and 3415) and four join two or three codas that S01 lists separately (176, 860, 1753 and 1882). Six A starts change at joined rows (175, 859, 1347, 1883, 2774 and 3228). For the other three, our short-gap filter skips lines 269, 1237 and 1379 and selects an earlier A.

Selecting common cases uses both releases retrospectively. Restricting S01 A to times with S19A Focal 0 gives −.00783 on 586 pairs. The paired date bootstrap interval for the motion difference S01 minus S19A is [−.02508, +.15220].

### Why did the model become so confident?

On the 23-click example M1 assigned .00839455 to the observed 6+ class. M2 assigned .000002942 and put .99998781 on five. In the 562 training pairs, each column was scaled including its padding zeros. The largest standardized value had a small coefficient. Contributions below use natural log odds of 6+ versus five.

| Interval | Nonzero training rows | Standardized value | M2 contribution |
| --- | ---: | ---: | ---: |
| 9 | 20 | 30.09 | −6.727 |
| 16 | 13 | 21.81 | −.905 |
| 22 | 1 | 58.47 | −.128 |

The full log odds went from −4.771 to −12.736. Setting standardized column 22 alone to zero leaves −11.293 bits versus M1. Zeroing 9 and 16 leaves −.478, and zeroing all three leaves −.294. These are single-case diagnostics with fixed weights. The modified inputs need not describe possible calls.

### Can the model ignore rhythm?

The metronome keeps M1 and replaces each of the first n−1 interval shares by 1/(n−1), leaving trailing zeros. This lets length enter nonlinearly. The combined model keeps those columns and adds the actual shares minus this vector. All rows below use motion. Positive scores favor the first model. The last two columns omit only the April test outcome above, keeping all fits.

| Bits per pair | S19A | S01 | S19A omit | S01 omit |
| --- | ---: | ---: | ---: | ---: |
| Metronome vs M1 | +.00616 | +.01371 | +.01132 | +.01277 |
| M2 vs metronome | −.04793 | −.01381 | −.03302 | −.01456 |
| Combined vs metronome | −.02312 | −.05395 | −.02057 | −.05671 |

With C fixed at 0.1, multiply only the 40 standardized deviations by α in {0, .03, .1, .3, 1}. For each outer date, hold out each of the other 12 in turn, fitting scales and weights on 11. Minimize pooled per-pair log loss, breaking ties toward smaller α, then refit on 12. Zero reproduced metronome probabilities within 4 × 10⁻⁹. Gains below compare this selection rule with the metronome.

| Date | S19A N | α | Gain | S01 N | α | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 9 | 0.3 | 0.047535 | 9 | 0 | 0.000000 |
| 2014-04-24 | 12 | 0.1 | -0.000220 | 12 | 0.1 | -0.000366 |
| 2014-04-29 | 8 | 0.1 | -0.000123 | 8 | 0 | 0.000000 |
| 2015-03-02 | 277 | 1 | -0.043030 | 286 | 0 | 0.000000 |
| 2015-03-19 | 43 | 0.1 | 0.000050 | 44 | 0 | 0.000000 |
| 2015-03-26 | 113 | 0.1 | 0.000361 | 117 | 0 | 0.000000 |
| 2015-03-31 | 12 | 0.1 | 0.000724 | 12 | 0 | 0.000000 |
| 2015-04-01 | 23 | 0 | 0.000000 | 23 | 0.1 | -0.000261 |
| 2015-04-07 | 7 | 0.1 | 0.000492 | 8 | 0.1 | -0.000960 |
| 2015-04-10 | 39 | 0.1 | 0.000355 | 39 | 0.03 | -0.000118 |
| 2016-04-24 | 5 | 0.1 | -0.004223 | 6 | 0 | 0.000000 |
| 2016-05-12 | 13 | 0.1 | 0.001102 | 13 | 0.1 | 0.000795 |
| 2016-05-13 | 10 | 0.1 | -0.000028 | 10 | 0 | 0.000000 |
| **Pooled** | **571** | | **−.020023** | **587** | | **−.000021** |

The 95% date bootstrap intervals are [−.03544, +.00493] and [−.000138, +.000045] from 10,000 resamples of scored dates without refitting. S19A lost 11.9193 bits on 2 March 2015 and recovered .4860 across the other 12 dates, for −11.4333 total. The rule chose zero on one S19A date and eight S01 dates. This describes model selection and says nothing about whether whales attend to rhythm.

### Why we stopped before forecasting entry

A separate one-second grid requires evidence that every focal start was sought even when others were inactive. REC, Bout and pressure cannot certify that. [T-1487](../current/deaf-surface.md) found entire exchanges absent from one tag table. On sw103a, S19A marks B at 3522.5789 and another at 3523.8355. We cannot verify a negative B label for [3523, 3524).

We checked [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), [T-3858](gap-and-mount.md), the [WhAM release](https://huggingface.co/datasets/orrp/DSWP) of 1,501 coda-selected clips, [selected May clips](marked-grid.md) and S06 v2. The 30 S06 five-channel WAV headers give 1,788 seconds with all 29 filename joins consistent on 13 April 2018. Headers cannot detect internal dropouts. The sensor files cover 2014–16 and [the array alone cannot identify B](../current/array-identity.md). No qualifying annotated coverage was verified. We did not fit a silence model.

### Replay the follow-up

From the repository root with the original dependencies plus pandas, use a fresh working directory. The optional last command reads only the archive inventory and WAV headers.

```sh
study="$PWD/experiments/ordered-rhythm"
work=$(mktemp -d)
cd "$work"
sh "$study/replay.sh"
python3 -I "$study/headers.py"
```

S19 means S19A. See matches.txt for annotation checks, motion.csv for pair contributions, logits.csv for all feature contributions, the motion logs for fixed controls, and S19-nested.csv and S01-nested.csv for all inner losses. The replay uses a separate copy of the original model adapted for this audit. It leaves the original plan, scoring code and substitution runs untouched.

## Later segmentation check

[Replaying this forecast under #4592](../../experiments/rhythm-repair/README.md)
reduced the guarded loss from .03112 to .00831 bits per start with
S01 split times. All four full-sample modes still favored the simpler
model. The comparison reused the same dates.
