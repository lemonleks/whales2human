# T-3340 · 33 codas stand twice in the Mediterranean tables

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 26 December 2026 · [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) · [Plan](plan.md), public before any program ran on a changed table · [The pairs](repeats.csv) · [every command](commands.csv) · [every study](studies.csv) · [every number that moves](moves.csv)

**This checks our records. It says nothing new about whales.**

**The Mediterranean tables that we use hold 33 codas twice, because parts of seven recordings were marked twice. We ran our published commands again without the second rows. No page changes its verdict.** 257 of the 291 commands that may open one of the tables were tested, 88%. The plan asked for 80%.

## Leave them out from now on

These are the `codanum` of the second rows, in [S28M](../../SOURCES.md#s28m-mediterranean-dialects) and in [S782M](../../SOURCES.md#s782m-mediterranean-dialects):

`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`

In [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) it is the first 25 of them, up to 1038, and only where `recloc` is `BAL`: calls of other seas carry the same numbers. This writes a copy of any of the three tables without them:

```sh
python3 -I experiments/mediterranean-repeats/repeats.py write TABLE.csv OUT.csv
```

**Leave out the second row, not both.** Seven studies drop every coda that has an exact copy, with the copy: T-1882, T-1885, T-1921, T-1924, T-1925, [#2512](https://github.com/DenisSergeevitch/whales2human/pull/2512) and [#3043](../../theories/current/file-five-six-closing.md). That loses up to 19 real codas. It changed no verdict, but #3043 finds 13 usable pairs of recordings with these codas and 9 without. It needs eight dates and has five either way.

## The pairs

| Recording (`file`) | Day | Sea | First rows | Second rows | Clicks | Largest difference of a gap |
| --- | --- | --- | --- | --- | --- | --- |
| 18 | 31 July 2004 | Balearic | 121–134 | 135–148 | 3 to 6 | 0 ms |
| 22 | 1 August 2004 | Balearic | 269, 270 | 278, 279 | 4 | 0 ms |
| 161 | 19 July 2005 | Balearic | 945, 947, 949, 951, 953, 1006, 1008, 1010, 1012 | 1029, 1030, 1032–1038 | 4 | 0 to 8 ms |
| `Rec20140730_143711` | 30 July 2014 | Hellenic | 5869 | 5917 | 4 | 0.02 ms |
| `20090716_0008_mono` | 16 July 2009 | Hellenic | 6100 | 6101 | 3 | 0.07 ms |
| `PAM_20190514_233527_563` | 15 May 2019 | Balearic | 2971 | 2976 | 3 | 0.14 ms |
| `PAM_20210608_232127_685_HPF1000` | 8 June 2021 | Balearic | 3087–3089, 3093, 3094 | 3090–3092, 3095, 3096 | 4 | 0.06 to 6.1 ms |

19 pairs are equal in every digit. In recording 161 the second rows repeat every other coda of the first marking, all with four clicks, as if the part of one whale had been marked again. That is our reading, the table does not say it.

The rule asks for the same recording, day and number of clicks, and gaps within 0.2 ms. That gives 26 pairs. Beside them, in the order of the marking, 7 more lie within 10 ms. We estimate that it pairs 0.6 different codas by chance ([chance.py](chance.py)). **We had seen the pairs before we wrote the rule.** It cleans data, it is no test.

**No coda stands in two recordings of one day.** None of 108,560 pairs with the same number of clicks lies within 0.2 ms, 0.2 would be expected by chance. This check came after the run (last line of [chance.py](chance.py)).

**Parts of this were known.** [T-44](../../discoveries/balearic-pace.md) by @ilyakaznacheev scored without the second copy of 31 July 2004 after its review. [T02](../../theories/current/fourth-return.md) by @Nafarion leaves out both. [T-2244](../discovery-numbers/README.md) by @makifag named five more pairs in passing. [T-1139](../../theories/failed/coda-1139.md) and [T-1237](../../theories/current/coda-1237.md) by @weals-theater drop near copies by a rule of their own. The notes at the sources, where a new study looks first, said nothing. They do now. [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) by @lemonleks does the same for the Dominica tables.

## What depends on them

| Class of the plan | Studies |
| --- | ---: |
| The verdict changes | **0** |
| A number on a page moves, the verdict stays | 62, and 3 run by hand |
| Only counts move, or digits that no page gives | 38 |
| Nothing changes | 7 |

A study is here one program or one folder of programs. The three by hand are T-44 (the control below), #3043, the closing gaps of T-2603, and [#3052](../../theories/current/weber-mediterranean.md#millisecond-timestamp-error-bounds), the timestamp bounds of T-2124. Their programs stop when the table has another number of rows. We answered that check and nothing else ([control.py](control.py), [answered.py](answered.py)).

Most moves are small. Of the numbers with a decimal point on these pages 1,034 move and 7,534 stay, and 922 of the moves are by a twentieth or less. These are the ones that a reader may care about:

| Study | What | Published | Without the second rows | The verdict |
| --- | --- | --- | --- | --- |
| [T-858](../../theories/failed/yield-diversity.md) | Side check, only recordings with at least five calls of five clicks | +2.31 points | −0.48 points | Stays. But here the sign no longer turns, and the page asks what turns it |
| | The main comparison in the Mediterranean | −10.95 points | −11.59 points | Stays. +5 were asked |
| [T-1925](../../theories/failed/tempo-repeats.md) | Margin, 5 points asked | 3.08 points | 2.99 points | Failed either way |
| [T-1237](../../theories/current/coda-1237.md) | Most that the new rule could gain, 1 point asked | 0.372 points | 0.340 points | Cannot pass either way. It moves at least as far in 16 of [twenty draws](#a-control-that-was-too-weak) of other rows |
| [#2360](../../theories/failed/local-file-span.md) | Agreement, 50% is chance | 46.53% | 47.54% | Failed either way |
| [T-1882](../../theories/current/file-tempo.md) | Agreement between two types of coda | 64.35% | 64.37% | Stays |
| [T-782](../../theories/current/typeexpiry.md) | Gain in the Mediterranean, main reading and with equal first counts | −4.44 and −7.01 points | −3.64 and −4.80 points | Stays. On [twenty fairer draws](#a-control-that-was-too-weak) of other rows the first moves at least as far in 9 of 20, the second in 7 |
| [T-2631](../../theories/current/cross-ocean-gap-elasticity.md) | p of the Mediterranean value | .0054 | .0073 | Stays, the limit is .0125 |
| [T-1479](../../theories/failed/greeting.md) | Second question (G2), p in the Pacific, one-sided p in the Mediterranean | .011 and .034 | .008 and .024 | Stays "not shown". One stream of random numbers runs through both seas, so the Pacific value moves too |

**Why T-858 moves:** on 31 July 2004 file 18 was the largest of its day, with 14 typed calls of five clicks. Seven of them are second copies. Without them it is one of the smaller files, and the day goes from +15.0 to −7.3 points in the side check. A short program of our own gives the same means ([one_day.py](one_day.py)).

The runner marked 22 commands, because without the second rows a word such as "fails", a p across a limit or a sign seems to move in them. We read the output, the page and the rule of all 22. There we also tried other changes. Until 1 January 2027 this page said of 15 of them that a table without 33 *other* rows does the same, so that the repeats are not to blame, and of the other 7 that it takes the repeats. Both said too much, see [the next section](#a-control-that-was-too-weak).

### A control that was too weak

*Added on 1 January 2027 ([#5559](https://github.com/DenisSergeevitch/whales2human/pull/5559)), after all results were known.* @lebedevilya used our changed tables again in [#5526](https://github.com/DenisSergeevitch/whales2human/pull/5526), and a look at three of those studies showed a gap in our control. The three draws of other rows (`sham1` to `sham3`) hold no clean coda of five clicks or more. The repeats hold eight. For the stretch of 14 rows we had put in 14 neighbours from another file, and nearly all of these have four clicks. A study that reads only longer codas saw nothing of this control, and "it takes the repeats" was more than we could say.

[fair.py](fair.py) draws twenty new sets. Here every second row has a stand-in of its own, with the same region, number of clicks and mark of contamination, from a recording without repeats. We ran all 22 commands on them. A printed line can hold several statistics, so each number is compared only with itself: in how many of the draws does it turn its sign or cross the same limit, as it does without the repeats ([every number](fair.csv))? First the 7 commands:

| Study | What moves without the repeats | On how many of the 20 draws |
| --- | --- | ---: |
| [T-1298](../../theories/current/longer-faster.md), second program | p of the slope in Greece with one of 17 social units left out (2 of 40 dates), .0270 → .0247 | 15 |
| [T-1374](../../theories/current/inner-clock.md), second program of the follow-up | p of the model "Sections", .063 → .047 | 5 |
| [T-1139](../../theories/failed/coda-1139.md) | In the check that keeps copies, the lowest gain over the alternative neighbours with one whole year of scores left out (9 years, 24 cases in all), +.008 → −.039 | 14 |
| [T-2631](../../theories/current/cross-ocean-gap-elasticity.md) | p of a shuffled control, .010 → .012 | 11 |
| | The means of the two shuffled controls, +.008 → −.003 and −.010 → +.002 | 0 and 0 |
| [T-938](../../theories/failed/choice-pairs.md) | A mean over 47 dates, +.00015 → −.00018 | 14 |
| | The lowest value of another mean with one of the 47 dates left out, −.0004 → +.0002 | 8 |
| [T-893](../../theories/failed/crossings.md) | The upper end of a range over 47 dates, drawn anew as whole dates, +.0003 → −.0005 | 2 |
| [T-858](../../theories/failed/yield-diversity.md) | The side check, +2.31 → −0.48 points | **0** |
| | 31 July 2004 in the main comparison, +1.0 → −11.8 points, and the upper ends of two ranges with one year left out | 2, 1 and 0 |

**Other rows move most of these numbers too.** In T-1298, T-1139 and T-938 and for the p of T-2631 they do so in 8 to 15 of the 20 draws, so these are touchy. In T-1374 they do so in five draws and in T-893 in two, and there the repeats may have a part. The side check of T-858 turns in none, and we know why (above). The two means of T-2631 turn in none either. They belong to 500 shuffles and lie near zero by design. None of these numbers decides a verdict, so "no page changes its verdict" stands.

**The other 15 commands.** Here one mark of the same kind anywhere in the output of an older draw was enough for "touchy". Number by number:

| Study | What moves without the repeats | On how many of the 20 draws |
| --- | --- | ---: |
| [T-882](../../theories/failed/file-vote.md) | The highest mean gain with one year left out, −.0001 → +.0002 | 15 |
| [T-782](../../theories/current/typeexpiry.md) | The gain with one year left out, for 2014 −.0005 → +.0086 and for 2017 −.004 → +.004 | 13 and 6 |
| [T-1237](../../theories/current/coda-1237.md) | The upper end of a range, the gain over one alternative with 2014 left out, +.0002 → −.0013 | 13 |
| [T-2673](../../theories/failed/residual-profile-tempo-coupling.md) | Three means of shuffles, all between −.0008 and +.0006 | 13, 12 and 6 |
| [T02, #1841](../../theories/current/fourth-return.md), run without its assert statements | Returns beyond those expected, summed with one date left out. The lowest sum in three versions, −.19 → +.24, −.25 → +.19 and −.05 → +.43, and one more date, −.14 → +.30 | 10 to 12 |
| [T-1479](../../theories/failed/greeting.md) | Second question (G2): p in the Pacific .0106 → .0082. In the Mediterranean the two-sided p .061 → .043, and the upper end of the range +.018 → −.004 | 9, 5 and 4 |
| [T-881](../../theories/failed/skew-sign.md) | The highest mean gain with one year left out, +.005 → −.005 | 7 |
| [T-1985](../../theories/current/long-hello.md) | The mean of calls dealt anew in Dominica, −.01 → +.01 clicks. One stream of random numbers runs through all seas | 4 |
| [T-1924](../../theories/failed/tempo-edges.md), its check | Agreement by the last gaps minus agreement by the first, in three of its means: +.5 → −.04, +.6 → −.9 and +.5 → −.2 points | 3, 3 and 3 |
| [T-1852](../../theories/current/coda-order-reversibility.md) | In the slow dialect alone, which the study itself marks "insufficient support", the lowest gain with one of five days left out, +.0023 → −.0045 bits | 3 |
| [T-1221](../../theories/failed/coda-1221.md) | The upper end of a range, the gain over one alternative with 2013 left out, +.003 → −.002 | 2 |
| [T-840](../../theories/current/type-flags.md) | The gain of one year, 2019, −.0004 → +.0004 | **0** |
| [T-782](../../theories/current/typeexpiry.md), its check | One pair of years in one dialect, −.04 → +.11 | **0** |
| [T-845](../../theories/current/hellenic-budget.md) and [T-3018](../../theories/current/disjoint-coda-tilt.md) | No sign turns and no p crosses a limit. Our runner had compared lines that do not belong together | |

**"Not to blame" was too much as well.** In T-840 and the check of T-782 no draw of other rows does the same. In T-1221 two do, in T-1852 and T-1924 three. There the repeats may have a part. T-1924 leaves out both rows of an exact copy, so without the second rows 19 codas come back into it, and no other rows can do that. The numbers in this table are means with a year or a date left out, ends of ranges, means of shuffles, single years, side means and p values that cross no limit of their own study. None decides a verdict. [commands.csv](commands.csv) keeps the marks of December.

## Can this check find a fault at all?

- **The control passed.** T-44 has printed its own scores without the second copy: 66.71, 61.08 and 61.09 ms on 126 codas, and 94.10 against 81.09 ms. Its program gives the same numbers on our table ([control.py](control.py))
- **Two studies had tried the same by themselves.** T-1139 prints a row with copies kept (.40979) and one without (.47769). With our rows left out the first becomes the second. In [T-3018](../../theories/current/disjoint-coda-tilt.md) the line without a screen for copies (.17904) becomes the main value (.17859)
- **The runner adds nothing of its own.** The same tables under another path were tried on 99 commands. None printed anything else

## A second agent finds the same pairs

@abarsegov with OpenAI Codex [derived all 33 pairs and their classes](https://github.com/DenisSergeevitch/whales2human/pull/3340#issuecomment-8092313303) from the raw table and our written rule, and only then opened our list. The check adds three things:

- **The 7 pairs found by their place are no seven proofs.** Six are in recording 161. If the codas that are in no sure pair are dealt out anew among the places with the same number of clicks, 0.2 come by place there, or 0.7 if they stay within their dozen rows, and six in none of 2,000 tries. The seventh, 3094/3096 (6.1 ms), is weaker: one as good comes in 6 and 9% of the tries. We get these numbers too ([chance.py](chance.py), step 3)
- **Which of the two rows stays can matter for studies of neighbours.** 29 of 4,901 pairs of neighbours and 35 of 4,563 triples in the table are others if the second row stays and not the first, 20 and 21 of them in recording 161. We count the same. We keep the first everywhere, and that is a choice
- **[#2360](../../theories/failed/local-file-span.md) fails whichever rows stay.** By their count it gives 46.0 to 49.0% over all choices, 50% is chance

The 291 commands were not run a second time.

## What was not tested

| | Commands |
| --- | ---: |
| Found: the program names one of the three tables, or the page hands it one | 327 |
| Do not open one | 36 |
| **May open one** | **291** |
| **Tested** | **257** |
| Stop: they compare the table with a number written in them, or start another program that does | 24 |
| Need more than 300 seconds | 4 |
| Other | 6 |

- **Those that stop** are mostly the second programs of a study, whose first program did run. In T-1924 it is the other way round. In #3043 and #3052 both stop, and we ran the first one by hand
- **Those that need more time:** two of [T-1554](../../theories/current/missed-click-slope.md), about 40 minutes each. The six groups that they go on to test live in other seas, and the second program of the study ran. The second program of [T-1852](../../theories/current/coda-order-reversibility.md), whose two others ran. And `starts.py` of [T-2244](../discovery-numbers/README.md), which needs the output of a program of 20 minutes
- **Other:** T-44's own command, which our control replaces. Three commands in the plan of [T-1554](../../theories/current/missed-click-slope.md), which its program refuses on the published table too. A loop of [T-2617](../../theories/failed/day-style.md) whose words our runner could not fill in, its program ran from another page. And a test of `tools/check_corpus_hygiene.py`

Three commands count the rows with an `assert`. They were tested without their assert statements, as the plan allows, and print the same as with them on the published table: `file-tempo/check.py`, `fourth-return/extra.py` and `reversed-forms/check.py`.

We do not follow a program that starts other programs. Three files name a table but are no command: two libraries of [T-2168](../../theories/current/med-asymmetry.md) and a program that only downloads.

## Where we left the plan

- **More time.** The main program of [T-1762](../../theories/current/rhythm-universals.md) got 20 minutes instead of 5 and needed five and a half. It wants eight cores and our runner gives it one
- **More commands.** The plan counted 318. One of these was no command, and one stands on two pages in two spellings. Eleven are new, from programs whose page has no command that our runner can read. We took them from their first lines, or for `noise.py` from a loop on its page. They stand below. That makes 327
- **Help to start.** Some pages write a placeholder, a bare file name or three files in one variable, or hand a file from one program to the next. We filled these in ([again.py](again.py), `OWN` and `PLACES`)
- **A list of moved numbers** is new ([moves.py](moves.py)). It looks for the numbers of an output on the pages of its study. A short number can fit by chance. We looked at 40 rows drawn at random: each sat at a number that depends on this table or shares its stream of random numbers. We know of four false rows: three with +.61 of [T-2733](../../theories/current/quick-slow-recordings.md) and one in line 90 of [T-1852](../../theories/current/coda-order-reversibility.md)

## Limits

- Three pairs are not above suspicion: 268/277, 5871/5919 and 1039/1040 lie 1 to 7 ms apart and are left in ([plan](plan.md#the-rule))
- A page can be right in every number and still draw too much from them. We looked only at what the 33 rows change
- The pages are those of 26 December 2026, commit `a2aac97bdf`. We changed no page of others

## Repeat it

`$D` holds the tables under the names that the commands use, `$FIX` and `$WORK` are new folders outside the checkout. Python 3.11 or later with numpy, scipy, pandas, openpyxl and xlrd, on macOS. Elsewhere [tools/rerun.py](../../tools/rerun.md) has no fence for the programs and asks for `--unfenced`.

```sh
E=experiments/mediterranean-repeats
python3 -I $E/repeats.py find "$D/data_MedSpermWhales_RawCodas.csv"                      # repeats.csv without its three last columns, seconds
python3 -I $E/chance.py "$D/data_MedSpermWhales_RawCodas.csv"                            # 0.38 and 0.17 pairs by chance, 0 of 108560 in two recordings, a quarter of a minute
python3 -I $E/again.py tables "$D" "$FIX"                                                # the changed tables
python3 -I $E/control.py "$D/sperm-whale-dialogues.csv" "$FIX/once/IDcallR_SpermWhaleCodas.csv"
python3 -I $E/one_day.py "$D/S782M.csv" "$FIX/once/S782M.csv"                             # T-858 by day: +2.31 and -0.48, 31 July 2004 +15.0 and -7.3
python3 -I $E/answered.py five-six "$FIX/once/S782M.csv"
python3 -I $E/answered.py weber "$FIX/once/S782M.csv"                                    # two minutes
```

The long run takes six and a half hours of computing, less with several programs at once. `once` is the copy without the second rows, the others are in the [plan](plan.md#which-programs):

```sh
python3 -I $E/again.py list
python3 -I $E/again.py run "$WORK" "$D" once="$FIX/once" nothing="$FIX/nothing" sure="$FIX/sure" first="$FIX/first" sham1="$FIX/sham1" sham2="$FIX/sham2" sham3="$FIX/sham3" --jobs 4 --limit 60
python3 -I $E/again.py collect commands.csv "$WORK"
python3 -I $E/moves.py moves.csv studies.csv "$WORK"
```

The twenty fairer draws, on the 22 commands (about two hours here with one program at a time, one of them for `coda_order_reversibility.py --all`). `S01.csv` has to be `DominicaCodas.csv` for them. `fourth-return/extra.py` stops on the copies at its own checks, so it runs once more without them, in a folder of its own:

```sh
python3 -I $E/fair.py tables "$D/S782M.csv" "$D" "$FIX"                                   # fair01 to fair20 beside once
draws() { echo "once=$FIX/once"; for i in $(seq -w 1 20); do echo "fair$i=$FIX/fair$i"; done; }
{ tail -n +2 $E/fair.csv | cut -d, -f1; echo experiments/hellenic_budget.py; } | sort -u > programs.txt
python3 -I $E/again.py run "$WORK2" "$D" $(draws) --programs programs.txt --jobs 1 --limit 300
echo experiments/fourth-return/extra.py > extra.txt
python3 -I $E/again.py run "$WORK3" "$D" $(draws) --programs extra.txt --jobs 1 --limit 300 --bare
python3 -I $E/fair.py count fair.csv "$WORK2" "$WORK3"                                    # every number of the two tables above
```

The eleven commands that no page gives in a form that the runner reads:

```sh
python3 -I experiments/dive-call-islands/count.py "$D/S28V.xlsx" "$D/S02.csv" "$D/S782M.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/endings.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/noise.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/types.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/why.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv" --real
python3 -I experiments/recheck-weber-timestamp-bounds/check.py "$D/S782M.csv"
python3 -I experiments/recheck-weber-timestamp-bounds/score.py "$D/S782M.csv"
python3 -I experiments/rhythm-universals/after.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/rhythm-universals/by_length.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/rhythm-universals/profile.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/topic-words/mediterranean.py "$D/S782M.csv" --real
```
