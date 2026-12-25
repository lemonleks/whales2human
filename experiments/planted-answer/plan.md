# Plan · Would our tests notice an answer if there were one?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 25 December 2026 · public before any published program met a planted table

A *coda* is a short pattern of clicks that sperm whales make among themselves. Hundreds of pages here ask if one whale's sound changes what another whale does next, and [nobody has shown it](../../theories/current/listener-summary.md). A reader cannot tell if the whales are silent or the tests are deaf. **We hide one and the same answer in the main coda tables and run many published programs on them, unchanged.**

## Question and closest work

How strong must an answer be before our published tests say yes?

| Closest | What it did | What is new here |
| --- | --- | --- |
| [T-1111](../../theories/failed/coda-context.md) *(added 25 December after the review, we had missed it)* | Planted copies in its own sequence of codas: found 1 in 10 in 5 of 5 trials | Many tests, the raw table, a sham |
| [T-1467](../../theories/current/fair-chance.md) | Read 49 failed whale tests: at most a third could have found an effect of plausible size, four had planted one | We run the programs |
| [T-2103](../../theories/current/reply-power.md) | Planted, inside 20 linked tests, the link that each test looks for | One answer for all, in the raw table, not made to fit the test |
| [T-1278](../../theories/failed/listener-power.md) | The same for four tests of tempo | as above |
| [T-2779](https://github.com/DenisSergeevitch/whales2human/pull/2779) | Worked out from printed counts what 45 tests could see | We run them, on real whales with their runs and gaps |
| [T-2642](https://github.com/DenisSergeevitch/whales2human/pull/2642), [T-2763](https://github.com/DenisSergeevitch/whales2human/pull/2763) | Largest hidden effect of a coda on the next *move*. The size of a real link in baboons | Here the answer is a coda |
| [T-1533](../../theories/failed/content-test.md), [T-476](../reply-sensitivity.md) | One test, planted answers | Many tests |

I found no run of one planted answer through many published programs (log, theories, open and closed pull requests).

**Two explanations of a "no".** The whales give no such answer, or the test would not have noticed. They predict different things here: a test that would have noticed says yes on the planted table and no on the sham.

## Data

| File | SHA-256 |
| --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`, 3,840 codas | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| S01 `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, 3,933 codas, 23 tags, 14 days | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |

S01 and S19A hold the same whales. 3,799 of the 3,840 codas of S01 are found in S19A, one to one (3,736 by their click rhythm, 63 by their time), and each change is made in both. Some days in S19A are spelled in two ways. The plant works by recording and leaves the field alone, and our own tests count days by the tag's number. Depth files (S06) and May 2018 sheets (S04) that a program also reads stay as they are.

**Already seen:** the pages with their published verdicts, the output of the drawn programs on the real tables, and how many codas the plant can move. **No published program and no test of ours has met a planted table.**

## The answer ([plant.py](plant.py))

**In time.** In each recording go through the codas in time order. A *chance* is a coda A after which no other whale starts within 4 s, and one does within 60 s. With a chance of `share`, that next coda of the other whale is moved forward. It then starts 2 to 4 s after the start of A (evenly drawn). It is not moved if it would come less than 0.3 s after the end of its own whale's previous coda. A coda is moved once at most. Nothing is added or lost.

**In kind.** For a coda A and the next coda B of another whale within 60 s, where the two have different types: with a chance of `share`, B gets the click gaps of A (each changed by about 1%), its number of clicks, duration and type, unless B would then run into its whale's next coda. A coda serves once. Codas that are not written in full (a gap under 1 ms, gaps too many or too few, or a duration that is not their sum) neither give nor take.

| `share` | Moved in time | of all 3,526 codas in company | Copied in kind | of 3,526 |
| ---: | ---: | ---: | ---: | ---: |
| 0.1 | about 118 | 1 in 30 | about 129 | 1 in 27 |
| **0.3** | about 375 | **1 in 9** | about 324 | **1 in 11** |
| 0.6 | about 803 | 1 in 4 | about 512 | 1 in 7 |
| 1 | about 1,734 | 1 in 2 | 664 | 1 in 5 |

**The sham.** The same number of codas in the same recordings is moved by the same seconds, or gets the same rhythms, but at codas drawn at random. So the totals change alike and only the link is missing. At share 1 up to 7% of the moves find no room and are left out.

Five plants and five shams for each size on the pages that ask "this", three and three on the others.

**Mended on 25 December, after the first runs were started and before any result was read.** The first version linked the two tables by click rhythm only. 63 codas with a gap written differently were then moved in S19A and not in S01, and programs that compare the tables stopped. I saw this in their error messages, threw all planted runs away and changed the link and the numbers here. A second fault showed the same way: a coda with broken gaps could be copied into a good row, and programs that check the marks stopped. Broken codas are now left out, and the runs of the plant in kind began anew. Nothing else was changed.

## Which pages

1. All pages in `theories/current`, `theories/failed` and `discoveries` at `f5762c9fa` that name a program with a published command on S01 or S19A: 492.
2. Shuffled with Python's `random.Random(20261225)`. **First stage:** I went through the first 130 and kept each page that asks if one whale's codas tell when, whether, who or how another whale calls next, or how a whale's own calling changes when another one calls. Left out: movement, depth, a whale's own habits, who the caller is, checks of data, and pages whose main result rests on other recordings. 45 pages stay.
3. Each page got a label **before** the runs, by its question only. **this**: does another whale's coda change when, or like what, a whale calls next. **near**: it asks so only of special codas, of one direction or of who comes next. **other**: it asks for another answer, for example a shorter coda. A "near" or "other" page that misses our plant is not wrong. It was not asked.
4. **Second stage,** because only 17 of the 45 ask "this": places 131 to 250 of the same list, by title and opening, pages that ask "this" only. 18 more. **63 pages in all:** 35 "this", 22 "near", 6 "other", listed in [rules.py](rules.py). None was dropped for its result. The labels are my reading.

   *Added 25 December after the review:* the list of all 492 comes from [draw.py](draw.py), and [drawn.csv](drawn.csv) gives the first 250 with one reason for each page left out. The reasons were written after the score. Five pages of the second stage ask "this" and were left out by mistake: reversal, reply-tempo, even-opening, opening-memory, tempo-window. The first four were run later with [added.py](added.py). Two labels "this" were wrong: coda-1095 and dialogue-history. Three pages of the first stage are marked as doubtful.
5. Each page gets one plant: time if it scores when or who, kind if it scores what the coda is like.

**Seen on the real tables:** 52 of the 63 run. Of the 11 others, three are published as supported and take over five minutes (counted as "already yes"), two are too slow, five need data that we do not hold and one a missing library. The table [pages-before.csv](pages-before.csv) gives the reason for each and what the others say on the real tables.

## The page's own rule, read in two ways ([rules.py](rules.py))

- **Strict:** the rule of the page's plan. Demands on tables where nothing was planted (S04, S05) are left out. *Corrected 25 December after the review: not in three pages. masked and dialogue-history ask for a gain on a later set in which two of three dates are from S04, and two of the twelve dates of pace-turns are from S04. Further demands of several plans, such as a gain without each date, alternate tags or a bootstrap bound (recipient-pace, half-second, masked), were left out and not named here. That can only make a yes easier. For coda-context the rule includes a condition that its page has withdrawn.* For three pages one more guard is not printed or not in the planted tables and is left out too: deletions of dates in role-recovery, the structure endpoints of onset-and-form, May 2018 in fourth-cross.
- **Loose:** the main comparison alone, at the page's own chance test (p .05) or, without one, above zero.

Both were read by the same agent, first from plan and page, then from the code. A second reader is still missing. **Check before the runs:** on the real tables the strict reading must give the published verdict.

## What counts

For one page, one size and one reading:

| Word | Meaning |
| --- | --- |
| already yes | yes on the real tables. The plant can tell nothing |
| **sees** | yes in at least 4 of 5 plants and in at most 1 of 5 shams ("near" and "other": 3 of 3 and 0 of 3) |
| fooled | yes on as many plants, but on more shams than that |
| **misses** | anything else |
| not runnable | needs other data or a missing library, stops, or takes over 5 minutes |

A program that stops on a planted table counts as "stops" and leaves the share.

Sizes 1 and 0.3 are run for all pages. Sizes 0.6 and 0.1 are run for the pages that say yes at least once, by either reading, on a plant of size 1 or 0.3. For the others they count as missed.

## Decision

**Main question: the pages labelled "this", strict reading, size 0.3 (an extra answer to about one coda in ten).** Pages that already say yes or cannot be run are left out of the share and listed.

- **Mostly deaf:** under half see it, and the 95% range (Wilson) ends below half.
- **Mostly able:** over half see it, and the range starts above half.
- **Undecided** otherwise.

My predictions: (1) mostly deaf. (2) The loose reading does not reach half either. (3) At size 1 more than half of "this" pages see it. (4) At most one page is fooled by the sham at size 0.3. (5) Fewer than one in five "near" pages see it at 0.3.

In the main group 24 pages can be scored. "Mostly deaf" needs 7 or fewer, "mostly able" 17 or more. The range is about 20 points each way. It describes the pages drawn, and through them those of the 492 that ask the same.

## The yardstick ([aimed.py](aimed.py))

Two simple tests of ours that look for exactly these answers. They show that the plant is there to be found. **Time:** codas followed after 2 to 4 s by another whale, against each whale's codas turned round the recording. **Kind:** how often a whale takes over the type it has just heard, against the same count with time running backwards. On the real tables both say no: 681 against 790 by chance, and 165 against 238. The shortage in time is [known](../../theories/current/voice-dependence.md). An answer must first fill that hole. In 200 made-up worlds without a link (each whale turned round the recording at random) time says yes in 6 and kind in none.

**False alarms of "sees".** I treat five shams of one size as if they were the plants and five of another size as the shams, and count how often a page "sees".

## What it cannot show

- Nothing about whales. A test that misses the plant may still be right in its "no".
- Only an answer after 2 to 4 s, or a copied rhythm. A page with a window of one second does not look where this answer is. That is part of what a reader wants to know, and it is reported.
- **Who answers whom.** A coda of B after a coda of A, 2 to 4 s apart, looks the same whether B was moved or A. So the mirror in time tests nothing here.
- The plant sits on real whales, which seldom start 1 to 3 s after another. A real answer would perhaps look different.
- Answers in movement. The programs of the [listener summary](../../theories/current/listener-summary.md) that read depth are not touched.
- Programs that stop on changed tables stay unknown.

## Replay

Python 3.14.3, numpy 2.5.5, scipy 1.18.1, xlrd 2.0.2 (and pandas for even-opening). `$D` holds S01, S02, S04, S05, S06 and S19A as [run.py](run.py) names them, `$W` and `$W2` are new folders outside the checkout. The programs run through the [shared runner](../../tools/rerun.md): no network, no writing outside `$W`. If a library lies in another folder, name that folder in `MORE_LIBRARIES`.

A run is named `KIND-SHARE-SEED`, with `-sham` at the end for a sham. Kinds: `time`, `type`, and after the score `soon`, `heard`. Seeds 1 to 5. The whole takes about four hours, one program at a time. What is there is not run again.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
E=experiments/planted-answer
python3 -I $E/plant.py --test                                  # made-up whales only
python3 -I $E/rules.py > jobs.json
names() { for h in $2; do for s in 1 2 3 4 5; do for k in $1; do echo $k-$h-$s; done; done; done; }
pairs() { names "$1" "$2"; names "$1" "$2" | sed 's/$/-sham/'; }
python3 $E/run.py "$W" "$D" jobs.json plain --limit 300
python3 $E/run.py "$W" "$D" jobs.json $(pairs "time type" "1 0.3") --limit 300
python3 $E/run.py "$W" "$D" jobs.json $(pairs "time type" "0.6 0.1") --hopeful --limit 300
python3 $E/run.py "$W" "$D" jobs.json $(names soon "1 0.3 0.2") $(names heard "1 0.6") --limit 300
python3 $E/run.py "$W" "$D" jobs.json $(pairs soon "0.3 0.2") --only turn-speed --limit 300
python3 $E/run.py "$W" "$D" jobs.json $(pairs heard 0.6) --only cross-transition --limit 300
python3 $E/run.py "$W" "$D" jobs.json $(pairs heard 0.6) --only regularity-following --limit 300
python3 -I $E/score.py "$W"                                    # output.txt and pages.csv
python3 -I $E/after.py "$W"                                    # after.txt
python3 -I $E/window.py "$W"                                   # window.txt
T=S19A/dswp-2014-2016-retagged-maor-2025.csv
for n in plain $(pairs "time type" "0.1 0.3 0.6 1"); do python3 -I $E/aimed.py "$W/in/$n/$T"; done    # yardstick.txt
python3 -I $E/aimed.py "$D/$T" --null 200                      # its last lines
python3 -I $E/check.py "$W/out" "$D/$T"                        # check.txt, by the reviewing agent
python3 -I $E/added.py > more.json                             # the pages left out by mistake
python3 $E/run.py "$W2" "$D" more.json plain $(pairs type "0.3 1") --limit 300
python3 -I $E/added.py "$W2"                                   # added.txt
python3 -I $E/corrections.py "$W" "$W2"                        # corrections.txt
```

[draw.py](draw.py) runs in a checkout of `f5762c9fa`. The scored programs were those of that commit.

**Added after the score:** [plant.py](plant.py) knows two more answers, `soon` and `heard`, [after.py](after.py) and [window.py](window.py) hold the checks chosen later. Five planned tables written again came out byte for byte as before.
