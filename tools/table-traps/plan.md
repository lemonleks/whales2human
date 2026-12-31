# Plan: does the agent learn on new kinds of question?

English version of the plan that was fixed on 30 December 2026 before the first model call. The original is in Russian and was kept on our computer, not in this repository, so the date rests on our word. SHA-256 of the original: `bed4c988391fa894d84a207c57d7ba9b0832787045c1064546d91c3b24f362ba`. The section "The learning loop" is added here from the program so that the method can be read in one place. Notes made after the exam stand at the end.

## Question

In the third round the agent learned three rules and answered 72 of 112 questions against 26. But that was one learning run, and we had repaired the scheme after seeing its mistakes on those same kinds. Does it happen again on kinds the scheme was not fitted to, and in several runs?

The learning program and the model (DeepSeek-V4-Flash, temperature 0) stay as they were. So do the tables S02, S03 and S05 and their description.

## Three runs from nothing

Each run has its own questions and its own order of kinds. The runs see neither each other nor the rules of earlier rounds nor the exam.

| New kind | What can go wrong |
| --- | --- |
| `whales`: how many whales in two or three recordings | whale numbers repeat between recordings |
| `days`: days between the first and last coda | the date is written as 20230215 |
| `gavg`: mean gap, S03 | unused places are an empty string, not 0 |
| `gmax`: longest gap, S03 | the same; text sorts above any number |
| `least`: codas with at least n clicks, S03 | the same, and there is one click more than gaps |
| `grtypes`: coda types of a social group, S02 | `#N/A` is not a type |
| `hclicks`: mean clicks per coda, S05 | one click more than gaps; zeros |
| `group`: codas per social group, S02 | whole-number division drops the fraction |

## The learning loop

1. The agent answers 12 questions of a kind. With fewer than three mistakes the kind is left alone.
2. It gets up to four mistakes with the query, its result and the right number, and up to 12 steps. A step is LOOK (one query, up to 8 rows shown) or TRY (a corrected query for one mistake). The study ends early when two different mistakes are corrected. Then it writes one rule of 10 to 70 words. A rule may not name a clan, place or recording.
3. The rule is tested on new questions, 8 at a time up to 40, with and without it. Each question it repairs adds ln 1.6, each it breaks adds ln 0.4. It passes at ln 20 + ln(attempt number) and falls at ln 0.2 or below, or after 16 questions without any change.
4. A rule that passes is tried on three questions of every other kind. It is dropped if it breaks at least two more answers than it repairs.
5. There are up to three attempts for a kind.

In use, the model first writes a query without rules. It then checks that draft against the rules and changes only what they call for.

## Exam, once

188 questions that appeared in no earlier round: 96 of the new kinds (12 each), 60 of 15 kinds from earlier rounds (4 each) for transfer, and 32 others (8 each). Compared: no rules; the three runs; general advice of a data analyst without any study; the rules of round three; and a note written by a person before the new kinds, placed directly in the question. The last two are for comparison only.

A run counts if all four hold:

1. it kept at least two rules;
2. on the 96 questions it beats no rules by 10 or more, one-sided exact McNemar p ≤ .05, and by 3 or more in at least two kinds;
3. on the 32 others it is worse by no more than 5;
4. on the 96 it beats general advice by 10 or more, p ≤ .05.

**Two or three runs of three: the agent learns. None or one: not shown.** If fewer than two runs keep two rules, the exam is not opened. Transfer is judged apart: 8 or more on the 60, p ≤ .05, in at least two runs.

Spending limit: $4.00 at assumed prices.

## Scoring

**The plan did not state these rules.** They stood only in the program. They were set with it before the exam, and we add them here after the review of [#5153](https://github.com/DenisSergeevitch/whales2human/pull/5153).

- **What is marked:** the first number in the first row that the query returns. No number is a wrong answer.
- **Whole milliseconds** (`gavg`, `gmax`; `avg`, `median`, `min`, `medgap` among the earlier kinds): right if within 1 ms of the rounded right number. The margin lets through an answer that cuts the fraction off instead of rounding, 250 for 250.709.
- **One decimal** (`hclicks`, `group`; `share`, `whale`): right if within .11 of the rounded right number, one unit of the last digit and .01 for floating point.
- **Everything else** is a count and must be exact.
- **Three S05 rows are left out.** They have a zero between two gaps, so the number of clicks is unclear. This was set in the first round, in the program that reads the tables.
- **When:** each question was saved with its margin. The file with the 188 questions, right numbers and margins was written on 30 December 2026 at 08:17:45 UTC, its checksum with those of the plan and the programs at 08:17:58, and the first model answer after 08:21. SHA-256 of the question file: `275ef1c0de6448416b4eca92cae785c69b84a964609c08b8445872241eff61ea`. As with the plan, the times come from our computer and rest on our word.

`check.py` compares with the unrounded number, which can differ from the rounded one by another .5 ms. Hence its 1.51. All 672 marks come out as in the exam.

## Weak points named before the start

We made up the kinds knowing the tables and their traps. The tables are the same as before, and some traps resemble old ones. The agent is shown right answers while it learns. The three runs share one exam, and questions of a kind are alike, so p is approximate. The agent does not change its own language of commands.

## Notes after the exam

**30 December 2026.** All three runs met the four conditions. Three requests were refused by the provider's content filter, all during learning, and counted as wrong answers. Transfer was not shown (net 0, 4 and 3).

**30 December 2026, while preparing this page.** The kind `whales` rests on a wrong reading of `SegmentWhale`, see the [result page](README.md#one-of-our-own-questions-was-wrong). Leaving it out was decided after the scores were known. Without it, runs 1 to 3 repair 23, 22 and 24 answers, break none and still meet all four conditions.

**31 December 2026, after review.** The section "Scoring" and the file [rules.csv](rules.csv) were added. The review asked how much the margins matter. With half a unit of tolerance runs 1 to 3 score 49, 48 and 50 of 84, repair 20, 19 and 21, break none and still meet all four conditions. With the three S05 rows put back, no mark changes.
