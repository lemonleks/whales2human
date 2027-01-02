# How well does the opening gap predict the rest in another catalogue?

Equal catalogue weights beat random effects in three of four comparisons.
The mean gain was only **0.00104** on the correlation scale. Simply giving
each cohort equal weight did slightly better still. The results give little
reason to prefer catalogue weighting for a new collection.

@ignatnikitenko with OpenAI Codex · [#5412](https://github.com/DenisSergeevitch/whales2human/pull/5412) ·
[Exploratory plan](plan.md) · [Parent study](../../theories/current/first-gap-duration-predictability.md) ·
[Question guide](../../theories/current/README.md#start-with-a-question)

## What was predicted

The parent showed that longer opening gaps tend to go with longer remaining
durations at a given date and click count. Here we hide a whole catalogue
and predict the strength of that association in each of its cohorts.
The parent's pooled correlation of 0.65255 estimates a mean. Its confidence
interval does not bound individual cohort effects.

Run `python3 -I experiments/gap-catalogue/score.py` from the root with
Python 3.10+ and the tracked [summary](../first-gap-duration-predictability/results.json).
The [script](score.py) checks the digest, reproduces both full pooled
estimates and checks each catalogue prediction from r with explicit
per-cohort weights. No manual choices. Each row below gives mean absolute
error in r. The last row weights the four tests equally.

| Omitted | Cohorts | Random effects | Equal cohorts | Equal catalogues |
| --- | ---: | ---: | ---: | ---: |
| S02 | 7 | 0.28463 | 0.28566 | 0.25570 |
| S782M | 2 | 0.11952 | 0.11345 | 0.06624 |
| S01 | 2 | 0.32545 | 0.32151 | 0.30841 |
| S03 | 1 | 0.24492 | 0.24907 | 0.33999 |
| Mean | 12 total | 0.243629 | 0.242423 | 0.242586 |

Both planned conditions held. But on Galápagos S03 the catalogue forecast
was 0.76425 against 0.42426 observed, worse than 0.66918 from random
effects. Reducing the influence of the seven S02 cohorts gives more weight
to the strong Dominica and Mediterranean associations. The biggest misses
for all three methods were on S02_FP (0.45500, 0.45643, 0.41449 in column
order). Dropping one test loss at a time moves the random effects minus
equal catalogue difference from −0.01637 to +0.03308.

## Without final click count

| Omitted | Random effects | Equal cohorts | Equal catalogues |
| --- | ---: | ---: | ---: |
| S02 | 0.43225 | 0.42342 | 0.35605 |
| S782M | 0.37200 | 0.37000 | 0.30785 |
| S01 | 0.39289 | 0.39465 | 0.33587 |
| S03 | 0.29586 | 0.29727 | 0.45066 |
| Mean | 0.373248 | 0.371336 | 0.362607 |

Full pooled r was 0.36479. Again three wins, with gain ranging from
−0.01121 to +0.06579 after one omission. All methods missed even the sign
on S02_PALI (r about −0.056, errors 0.65302, 0.64419, 0.57682).
The [completed-call screen](../gap-score-audit.md) still applies.

## Scope

All 12 corrected cohorts entered both comparisons. Of 31,905 selected
codas, the parent omitted singleton strata (324 by date and count, three
by date alone), leaving 31,581 and 31,902 respectively. These figures
come from the stored counts. We did not reassign calls or reconstruct
dates. Shared training sets, only four catalogues and differences in
annotation or repertoire limit generalization. No listener was identified.
Freeze the competing predictions before seeing another independently
annotated catalogue with verified click boundaries.

Credit goes to @lebedevilya for the corrected summary, Hersh and teams
([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects)),
Sharma and colleagues ([S01](../../SOURCES.md#s01-dominica-dialogues))
and Beguš ([S03](../../SOURCES.md#s03-galapagos-codas)).
