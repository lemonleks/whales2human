# The first winners fit, but too few forecasts can be issued again

T-5047 · 30 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[PR #5047](https://github.com/DenisSergeevitch/whales2human/pull/5047) ·
[Plan](plan.md) · [Argument and verification](proof.md) ·
[Joint starts](../../theories/current/joining-summary.md) ·
[Next test](../../theories/current/repeat-budget.md)

A single rule for pairing return times can reproduce the two observed
fractions of who starts next. The rule published in [T-3462](../race-ranks/README.md)
also gives **221.46** expected opportunities for a second forecast.
What if we want to predict both actual next starts, then update the
forecast after a new wearer-labelled start? Even changing to **any**
common pairing, keeping those winner fractions and reissuing the
unchanged aged clock for all other labels allows **at most 129.22**
expected eligible repeats on the original 846 histories. We observed
**177**, including **161** with a later mark.

This is a constraint on matching expectations on fixed lists. It is
possible for a realized count to exceed its expectation. There is no
sampling test here, and the histories overlap. [T-5041](../race-update/README.md)
already excluded one particular pairing under a stronger interpretation
of the two delays. Here the restriction covers arbitrary common rank
laws, including singular ones, and uses a type of repeat actually
present in the tables. It needs no hypothetical scheduled updates.

## What was counted

Use the [T-3462 selection and date exclusions from training](../race-ranks/plan.md#fixed-inputs-and-clock-construction)
and [T-5041 repeat rule](../race-update/repeat-plan.md). At s, one second
after an eligible W start, predict the next retained W and first
retained C within 15 seconds. W is the local wearer label. C combines
all other labels, including newcomers. The joined arm had a non-copy C
during the opening second. The plain arm had no C in that interval.
Fit [@venglov's T-1806 clocks](../../theories/current/after-overlap.md)
including corrected censoring, holding out the entire target date.
Retain T-3462's independent indicators of starting within the horizon
and its solo and joint marginal laws.

Count one trigger when W is next within nine seconds and gives a new
eligible decision one second later with no C yet. Allow further W.
A later mark is a support proxy, never required of the forecast. A
static opportunity requires the W delay to pass the prior-C age and
nine-second bounds, with C still absent one second later. It allows all
other eligibility and support checks to pass. An opportunity need not
be a trigger. The bound on actual triggers gives them the benefit of
the same relaxed eligibility.

[Both readers](sample.py) recover every trigger and exclusion. Each
of the three tables is fitted separately. There are 13 previously
examined dates, one selected tag per date, with simultaneous views
used for dispute screening. The 2014–2016 calendar roster and other
screens are [listed here](../race-ranks/plan.md). No date is new.
[Counts by date](static.txt) partition first decisions into no next
mark by nine seconds, C first, C by the second decision including ties
after a W-first ordering, ineligible W, trigger at the end, and trigger
with later support.

| Table | First | No mark by 9 s | C first | C by second | Ineligible W | At end | Supported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 846 | 48 | 415 | 188 | 18 | 16 | 161 |
| Either repair | 859 | 48 | 420 | 191 | 18 | 16 | 166 |
| Original without 061 | 496 | 33 | 209 | 128 | 13 | 10 | 103 |
| Either repair without 061 | 502 | 33 | 211 | 131 | 13 | 10 | 104 |

Score the two winner fractions only on their resolved first histories,
tolerance 10⁻⁶ per fraction. All first decisions enter the repeat sum,
including the 40 unresolved on each full table. Omission of sw061b
(2 March 2015) is at evaluation only. Its observations still train
the other clocks. This date contributed 350 original requests and 58
supported repeats. The omission checks influence, with no new fit of
the marginal clocks, and gives the pairing a fresh chance at the
remaining targets.

## What survives the controls

The last two columns are outer bounds rounded **up** to hundredths.
The two middle columns are numerical integrations. Original means
the unchanged annotation. “Split” uses the repaired rows with accumulated
intervals. “S01” uses the same repair with S01 start times.

| Table | C wins joined, plain | Supported / all triggers | Independent opportunities | Static witness | Static upper | Repeat upper |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original | 98/262, 323/544 | 161 / 177 | 213.45 | 221.46 | 250.24 | 129.22 |
| Split | 100/266, 326/553 | 166 / 182 | 226.49 | 230.33 | 268.06 | 157.26 |
| S01 | 100/266, 326/553 | 166 / 182 | 226.54 | 230.85 | 268.03 | 157.23 |
| Original without 061 | 46/159, 167/309 | 103 / 113 | 146.74 | 149.62 | 167.35 | 80.48 |
| Split without 061 | 49/162, 166/312 | 104 / 114 | 153.54 | 157.39 | 178.75 | 103.69 |
| S01 without 061 | 49/162, 166/312 | 104 / 114 | 153.62 | 157.84 | 178.74 | 103.74 |

* **Winner feasibility.** [Static calculations](static.txt) verify both
  fractions for every construction, to within 10⁻⁶ in each reader.
  The original uses the published 2,048-bin mixture. For each sensitivity
  the additional positive control fits a 128-bin law on the first reader
  and checks it in both. Every witness supplies more opportunities than
  even the full trigger count. Static upper bounds by themselves would
  not establish this. Independent ranks drop the winner constraints.
* **Repeat constraint.** [All grid results](solve.txt) show integer
  upper bounds in units of 10⁻⁹, followed by the four nonnegative
  winner multipliers in units of 10⁻⁸. The two readers start separately
  from the source files. Grid 64 separates the original with and without
  061. On both repairs that grid misses the full trigger count but
  leaves the supported target open. Grid 128 separates both full
  repairs. Without 061, grid 128 still leaves the supported target
  open. Grid 256 resolves it by less than one expected repeat.
  Stop at the first strict separation for each comparison.
* **Limits.** This says nothing about a trigger rate in nature.
  The original already has [three observed W delays with zero fitted
  cumulative probability](../race-update/README.md#was-a-single-clock-already-impossible).
  We retain those requests. The aggregate comparison does not require
  matching their exact times. Different status dependence, pairing
  rules varying by history, a changed C clock, a discarded losing
  delay or a forecast conditional on less history can escape this
  restriction. The static constructions need not describe a coherent
  sequence across windows.

## Inputs and replay

[Shane Gero and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
collected and originally annotated these recordings. Use Assayag,
Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged table at aab40e2 and Sharma, Gero, Payne, Gruber, Rus,
Torralba and Andreas with Project CETI's [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues at 7228c8e. The article for S01 is CC BY 4.0. Standalone
dataset terms are unclear for both tables. Link only. The two
[@sergey-nechaev repair settings](https://github.com/DenisSergeevitch/whales2human/pull/4592)
change annotations of the same observations. Reconstruct from the
two CSV files, with [these exact input links and repair snapshot](../race-update/replay.md#files)
and [checked digests](../race-update/pins.sha256). Do not pool dates
across versions. No independent source assignment, attachment,
hearing or coverage is assumed. [Known faults](../../tools/known-faults.md)
include shared marks, role reuse on 061, gaps near the surface and
post-detachment labels on 106. We keep the original forecast request
definition to audit those labels, including disputed biological
interpretations. No movement or IPI score is used.

From the repository root, set D to the directory with retagged.csv
and sperm-whale-dialogues.csv. Set M to the pinned s19a-rows
directory at 0bda57ab from the linked instructions. With LF files,
Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd experiments && sha256sum -c repeat-budget/helpers.sha256)
python3 -IB experiments/repeat-budget/tests.py
for task in static solve
do
    python3 -IB "experiments/repeat-budget/$task.py" "$D/retagged.csv" \
        "$D/sperm-whale-dialogues.csv" --mender "$M"
done
```

Expected [small checks](tests.txt), [counts and constructions](static.txt)
and [bounds](solve.txt). No downloads or manual choices within the
programs. Run with assertions. Other solver versions may select
different feasible witnesses or prices. Only the explicit checks
establish the reported comparisons. The same data informed the
question. No discovery or translation check changes.
