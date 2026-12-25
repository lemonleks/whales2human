# Dolphins that kill porpoises arrive. Do our visitor rules see it, and does our mirror in time throw it away?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

Four of our pages ask if one kind of whale falls silent after another kind, or a boat, has come: [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752), [T-2769](https://github.com/DenisSergeevitch/whales2human/pull/2769), [T-2672](../../theories/failed/killer-whale-visits.md) and [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757). Three ended with "no" or "cannot tell". None could show that its rule notices a real reaction between two kinds of toothed whales.

Off northeast Scotland the answer is known. Bottlenose dolphins there kill harbour porpoises, and porpoises give way to them. So we run the four rules on that sea.

1. **Do the rules see it?** And would they still, if only a half or a quarter of the dolphin visits mattered?
2. **Do two safety checks of these rules throw a true reaction away?** A porpoise may hear dolphins from far off, long before our recorder does. Then it is gone *before* the arrival we date.
   - **The mirror:** the same count with time turned round. The rule says "loss" only if more is missing after the visit than before it.
   - **The choice of visits:** a visit is used only if the listener was heard in the hours before. Animals that left early are never looked at.

## Closest results

- **[Williamson and others 2022](https://doi.org/10.1111/mms.12839), the same firth, summers 2009 to 2011. The reaction is their finding.** In the inner firth the chance to hear porpoises in an hour falls from about .3 a day before dolphins to about .2 three hours before and about .1 one hour after (my reading of their figure 4). It is back two to three hours later. They say that porpoises may hear dolphins before the recorder does. They also name the other reading: the two kinds may like different conditions.
- [Graham and others 2017](https://doi.org/10.1002/ecs2.1793) made the recordings used here and looked at pile driving, not at one species after the other. "Bottlenose dolphins and harbor porpoises were not excluded" from the building site.
- [Nuuttila and others 2017](https://doi.org/10.1007/s00227-017-3081-5) (Wales): porpoises peak at night and around slack water, dolphins after sunrise and in the running ebb (read as abstract). So hour and tide must be matched.
- [T-2794](https://github.com/DenisSergeevitch/whales2human/pull/2794) (open) runs T-2706 and T-2757 on porpoises and ships in the outer firth. Same measure, the missing share, so both can stand in one table. Other recordings, years and visitor.
- A sister study (branch `research/nobody-came`) runs the same programs on dates when nobody came. It names the gap filled here: "Visitors that choose their time ... Nothing here looks for the second."

No page of this project tests its mirror against a reaction that begins before the recorder hears anything. T-2672 says: "a loss that is as large in the mirror is not an effect of the calls." If question 2 ends in "yes", that sentence is too strong.

## Data

[Zenodo 5005647](https://zenodo.org/records/5005647), CC0, Graham and others 2017, new here. [Checksums](inputs.sha256). Click recorders in the inner Moray Firth, July to October 2013 and 2014.

- **One row per encounter** of each species: recorder, start to the minute, length. Only encounters that *began* between 06:00 and 18:00 are in the table.
- **One row per recorder and day** says which days were recorded.
- **How gaps were joined.** The paper does not say it in the main text and I could not open its appendix. [A later paper of the same group](https://doi.org/10.1038/s41598-019-38900-4) uses 10 minutes and cites this one. So a pause under 10 minutes counts as presence.
- **Known faults.** At recorders 1, 117 and 124 encounters of one species overlap (237, 207 and 133 times for dolphins), as if two devices stood there. We take the union. Encounters under way at 06:00 are missing.

**Pieces.** Everything is put into pieces of 5 minutes. A piece holds a species if any encounter touches it. The record of a day is 06:00 to 18:00. Night counts as not recorded.

**Pile driving in 2014.** The table names days, not hours. We leave out the 13 days with impact piling, the loud kind, and report the score without all 64 piling days and with all days.

| Counts, [nothing about porpoises after a visit](results/count.txt) | |
| --- | ---: |
| Recorders, recorder days, dates | 29, 5,178, 233 |
| Pieces with porpoises, with dolphins | 2.2%, 2.9% |
| Hours with porpoises | 10.2% |

**What was already seen.** The published curve. Counts above. Porpoises at times without dolphins, in made-up tables. No number of porpoises after a real visit, and none before a visit beyond the count of visits that qualify. A first small run of made-up tables led to one change: the reference for "before" is now the same hours one day away, because 6 to 4 hours before was too noisy.

## The four rules

The programs run as committed ([visitors.py](visitors.py) checks their SHA-256). They already work in minutes and hours, not days. **Scaling rule: every constant stays unless a record of 12 hours a day makes it impossible.** That happens twice.

| Rule | Visit | Time scored | Listener before | Changed | Visits scored |
| --- | --- | --- | --- | --- | ---: |
| T-2752 | gap of 3 h, at least 2 pieces, under 6 h long | 15 to 135 min after the last visitor click | last 2 h | nothing | 89 |
| T-2769 | gap of 75 min, else the same | 15 to 75 min after | last 2 h | its second visitor (common dolphins) does not exist here, so its answer is "fewer" and not "after pilot whales only" | 246 |
| T-2672 | gap of 3 h | first three hours without the visitor among the next six | last 3 h | gap 12 h → 3 h. Weeks are drawn with all recorders together, as they stand 1 to 5 km apart | 252 |
| T-2757 | first hour after 2 h without | next 2 h | last 2 h | 4 h → 2 h on both sides. With 4 h only 20 visits are left, with 3 h 57 | 97 |

**T-2777 is left out.** It counts days on which boats met whales and needs the number of trips. Porpoises are back within hours.

Common to all: comparison times lie at the same recorder, 2 to 30 days away, near the same time of day, on at least 5 days, with no dolphins around and the same class of porpoise activity before. **Missing share** = 1 − heard / expected. Ranges (95%): whole calendar weeks drawn again. "Loss" needs a range above 0, a loss of at least 10% (T-2752, T-2769), 15% (T-2672) or 8% (T-2757), **more missing than in the mirror** (5% point of the difference above 0), and a smaller loss that remains without any one recorder and summer (T-2757: month). "No" is a range below 25% (T-2757: 20%).

## Own curve: every arrival, with or without porpoises before

- **Arrival:** the first piece with dolphins after 3 recorded hours without. 2,206 arrivals on 225 dates in 36 weeks.
- **Blocks:** −6 to −4 h, then hour by hour to the first dolphin click, then +1, +2, +3 and +3 to +5 h after the last one. Nothing is scored while dolphins click, so their clicks cannot hide porpoises.
- **Comparison:** same recorder, 2 to 60 days away, within 1 hour of the time of day **and within 1 hour of the same state of the tide** (12.42 h from high water to high water), at least 5 days, no dolphins from 3 h before to the end of the block. After a visit a block counts only if no dolphins come back before its end.
- **Same hours a day away:** the 3 hours before, one day earlier and one day later, if free of dolphins. If porpoises merely shun the *days or weeks* in which dolphins come, as much is missing there.
- **Dolphins 1 to 5 km away, not here:** times when dolphins come to a recorder 1 to 5 km off (straight line, land ignored) and none is heard here from 3 h before to 3 h after. 1,227 times. Only reported. A loss here would speak for hearing at a distance.

## Rivals

| Explanation | What it predicts |
| --- | --- |
| Porpoises hear dolphins early and leave | less before the arrival than at the same hour and tide, and less than a day away. The loss is deepest near the arrival |
| Porpoises react only when dolphins are here | nothing missing before, a loss after |
| The two like different hours or tides | gone when hour and tide are matched |
| The two like different days or weeks | as much missing a day away |
| Dolphin clicks hide porpoises | gone when only time without dolphins is scored |
| Dolphin clicks are taken for porpoises | *more* porpoises just before and after dolphins |

One rival stays: something that changes within hours, such as fish or fresh water, and suits one species and not the other.

## Decision

**First condition.** The reaction must be there: own curve, 2 h after, range above 0 and loss at least 10%. If not, the yardstick fails and question 1 has no answer.

**Question 1**

| Answer | Condition |
| --- | --- |
| The rules see it | at least two of the four print "loss" |
| The rules do not see it | none prints "loss" |
| Mixed | one does |

If the rules see it: real visits mixed with visits of nobody, a half and a quarter real, 40 tables each. "Still seen" means "loss" in at least 80% of tables. "No" and "undecided" are told apart in every line. An "undecided" is not a wrong answer, a "no" is.

**Question 2.** First: is there an **early loss**? It needs, in the 3 h before, a range above 0 and a loss of at least 10%, **and** more missing than a day away (range of the difference above 0).

| Answer | Condition |
| --- | --- |
| **The mirror throws a true reaction away** | early loss, and in at least two rules every condition for "loss" is met except the mirror |
| **The choice of visits hides it** | early loss, and in at least two of T-2752, T-2769 and T-2672 the missing share is under half of the own curve's 2 h after |
| **Both** | both lines |
| **Neither does harm here** | early loss, and neither line |
| **No early loss shown** | otherwise. Then real data say nothing on question 2, only the made-up tables do |

**What could this study detect?** The own curve sees a loss of a quarter in 45 to 57% of made-up tables and a loss of half in 97 to 100%. The published loss is about half. The single rules are much weaker here (next section), so "undecided" is the likely answer of a rule and would not mean that porpoises stay.

## Can the rules see it? Can they be fooled?

[results/trials.txt](results/trials.txt), 60 made-up tables a row. Every dolphin visit moves by whole days to a time at the same recorder without dolphins. The porpoises stay as recorded, except for what is planted: at a share of the visits all porpoises are gone, until 2 h 15 min after the last dolphin click. Fewer made-up than real visits can be scored (about 53, 200, 105 and 25 against 89, 246, 252 and 97), so the shares below are too low for the real table.

**Share of tables with the answer "loss" / stopped by the mirror alone**

| Planted | T-2752 | T-2769 | T-2672 | T-2757 | Own curve above 0: 3 h before, 2 h after |
| --- | --- | --- | --- | --- | --- |
| **Nothing** | .03 / .05 | .05 / .02 | .03 / .03 | .02 / .05 | 0, 0 |
| Dolphins come within hours in which porpoises are few | .02 / 0 | .02 / 0 | .02 / .10 | 0 / .05 | .52, .55 |
| The two like different halves of the tide | 0 / .10 | .02 / .17 | .03 / .20 | .05 / .10 | 0, .03 |
| 25% of visits empty the place, from the first click | .17 / .17 | .23 / .12 | .17 / .07 | .13 / .07 | 0, .57 |
| 50%, from the first click | .43 / .23 | .67 / .23 | .53 / .22 | .25 / .23 | 0, 1 |
| 75%, from the first click | .65 / .30 | .80 / .20 | .67 / .30 | .37 / .42 | 0, 1 |
| 50%, from 1 h before | .18 / .17 | .13 / .23 | .28 / .42 | .18 / .13 | .28, 1 |
| 25%, from 3 h before | .08 / 0 | 0 / 0 | .03 / .10 | .05 / .03 | .47, .45 |
| **50%, from 3 h before** | **.02** / .08 | **.02** / 0 | **.03** / .15 | **.18** / .07 | 1, .97 |

What this shows before any real visit is scored:

- **False "loss" answers:** at most 5%, also when the two species only like different tides. There the mirror does its job: it stops 10 to 20% of tables.
- **"Early loss" by chance:** the 3 h before are above 0 in none of the tables without a link. The difference to a day away is above 0 in 7 to 8%, because the hours a day away lean to 5 to 11% *more* porpoises. Both conditions together: 0. But if dolphins come within hours in which porpoises are few, an "early loss" appears in about half of the tables. **The own curve cannot tell that from hearing.**
- **A reaction that begins 3 h before is invisible to three of the four rules,** even if every second visit empties the place. They print "loss" as seldom as when nothing happens. The mirror is not the main cause. The rules look only at visits with porpoises in the 2 or 3 hours before, so they drop the very visits at which porpoises had left. In the visits that remain nothing is missing (−4%, +5%, +20%, +8%).
- **The mirror costs something too.** With a reaction that begins at the first click there is nothing in the mirror to find, and still it alone stops 7 to 42% of tables. Few visits have porpoises after them, so the mirror is a rough number.
- **Dolphins 1 to 5 km away, nothing planted:** the hours around lean by −6 to +10%, the time earlier than 3 h before by +13 to +21%. So only a loss well above 10% in the hours −3 to +2 would mean something.

These points are properties of the rules on made-up visits. The score asks if the real sea is such a case.

## Predictions

| | Prediction |
| --- | --- |
| Own curve, 2 h after | 45% missing (30 to 60) |
| Own curve, 3 h before | 25% (10 to 40), and more than a day away |
| Rules that print "loss" | one of four, T-2769 most likely |
| Rules stopped by the mirror alone | none or one |
| Choice of visits | hides it: the rules see less than half of the loss |
| Dolphins 1 to 5 km away | 10% in the hours around, range includes 0 |

## What the outcome would change

- **Mirror throws it away:** a suggestion for our pages: "as much missing before as after" should be read as "not an effect *that starts when the recorder hears the visitor*", and hours further back should be shown.
- **Choice hides it:** pages that use only visits with whales before should also report all visits, as T-2672 and T-2752 did on the side.
- **Rules see it at a quarter:** the "no" of our pages gains weight, for listeners like this one.
- A dated note goes only on this contributor's own merged page T-2672, and only if question 2 ends in one of the first three lines.

## What it cannot show

- **Anything about sperm whales.** Porpoises are small, click almost always, flee fast and are heard within a few hundred metres. Sperm whales are heard over many kilometres and dive for an hour. If the arithmetic works here, it can work there. It does not follow that sperm whales react, or that a "no" there is right.
- **Why porpoises are missing:** hearing, a shared cause within hours, silence or flight.
- **A new reaction.** It is published. The recordings are of other summers than in that paper, but of the same firth and the same dolphins.
- **Nights.** The table has none.
- **A held-out summer.** 89 to 252 visits are too few to set 2014 aside. Both summers are shown apart.

## Commands

Python 3 with numpy, one processor. RULES is a folder with the four programs, DATA one with the files.

```sh
git show 0cbf79c8c:experiments/pilot-whale-visits/arrivals.py > RULES/arrivals.py
git show 01a189d22:experiments/quiet-for-pilot-whales/quiet.py > RULES/quiet.py
git show 66bf77928:experiments/boat-starts/boats.py > RULES/boats.py
git show b0a770703:experiments/killer-whale-visits/visits.py > RULES/visits.py
python3 -I visitors.py DATA RULES count
python3 -I visitors.py DATA RULES trials 60 7
python3 -I visitors.py DATA RULES score
python3 -I visitors.py DATA RULES thin 40 3
python3 -I check.py DATA
```

## Notes of 25 December 2026, after the score and an independent review

Nothing above was changed. The review found that a reader with this plan and the files cannot reach our counts, because the constants inside the four committed programs are not written out here. They are:

| | T-2752 | T-2769 | T-2672 | T-2757 |
| --- | --- | --- | --- | --- |
| Unit | pieces of 5 min | pieces of 5 min | whole clock hours, all 12 pieces recorded | whole clock hours, all 12 pieces recorded |
| Comparison: time of day | within 1 h, in steps of 10 min | within 2 h, in steps of 10 min | within 2 h | within 1 h |
| Comparison: days | 2 to 30 days away, at least 5 days | the same | **more than 24 h away**, up to 30 days, else up to 60, **at least 5 hours (not days)** | 2 to 30 days away, at least 5 days |
| No dolphins at the comparison time | 3 h before to 3 h after | 75 min before to 75 min after | 3 h before to 6 h after | 2 h before to 2 h after |
| Must be recorded | 3/4 of each hour before and of the scored time | 3/4 of each hour before, half of the scored time **and free of dolphins** | the 3 hours before | 2 h before to 2 h after |
| Porpoise activity before: classes | share of pieces in the last hour and in the hour before it: 0, up to .5, above .5 | the same | the same classes for the last hour and for the mean of the two before it | last hour: 0 or a third of the hours with porpoises, hour before it: 0, up to the middle value, above |
| If both hours cannot be matched on 5 days | the last hour alone | the last hour alone | no such step | the last hour alone |
| Dolphins in the scored time | cannot be there (3 h gap) | such pieces are dropped | such hours are skipped | **scored all the same** |
| Range | as drawn | made wider by a quarter (× 1.25) | as drawn | as drawn |

"Without one part" means without one recorder in one summer, for T-2757 without one month of 31 days. Weeks begin on Thursday for T-2752 and on Monday for the others.

**Three corrections to the text above**

- "Common to all: 2 to 30 days away, on at least 5 days" is wrong for T-2672, as the table shows. With the wording of the plan T-2672 scores 188 visits and not 252, and 40% are missing (23 to 57) and not 44%. The answer is still a loss ([review_check.txt](results/review_check.txt)).
- "Dolphin clicks hide porpoises: gone when only time without dolphins is scored" is tested by three of the rules and by the own curve. T-2757 scores hours with dolphins too. Its own program also gives the value for hours without dolphins. `score` did not print it. [after_review.py](after_review.py) does.
- **A rival was missing.** The program that sorts clicks may not name both species in the same minute. [Cosentino and others (2024)](https://doi.org/10.1121/10.0025304) found that for the F-POD, the successor of the recorder used here. Porpoises would then vanish from the table while dolphins click.

`check.py` took these constants from the programs, not from this plan. So it checks the arithmetic, not whether the plan was complete.

Commands added after the score:

```sh
python3 -I after.py DATA RULES
python3 -I mix.py DATA RULES 30 200 5
python3 -I review_check.py DATA
python3 -I after_review.py DATA RULES 1000
python3 -I mirror_choice.py DATA RULES 20
```
