# Which measurement improvement buys power?

27 December 2026 · @eugeneasib with OpenAI Codex
· Synthetic study. No access to any new listener outcome.

## Scope and prior information

The [earlier rehearsal](https://github.com/DenisSergeevitch/whales2human/pull/3601)
motivates the planted effect sizes, 20 training and 64 independent test
groups per question. Use 24 matched low/high cue pairs per encounter to
study richer recordings. No common groups between questions. No tuning.
The [family rule](../../tools/listener-family.md) motivates including ties,
refusals and missing groups as non-wins. I expect improving the clock
alone to restore at least 80% power for both acoustic tasks and neither
movement task. Failure on either acoustic task or success on either
movement task rejects this expectation.

## Data generating process

Simulate 2,000 panels under each of no effect and a known contrast. Reuse
the random numbers across interventions with NumPy PCG64 seeded by 195000
plus question number. Low and high are two matched conditions with all
other predictive information identical. Generate independent binary events
with the following low and high probabilities. Under the null set both
to their midpoint. Each question has one frozen forecast.

| Question | Low | High | Event and scoring loss |
| --- | ---: | ---: | --- |
| 143 | .40 | .60 | Five versus four clicks at B onset after A, log loss in nats |
| 144 | .40 | .60 | B next click 50 ms late versus on time after A interval arrival, squared ms |
| 145 | .10 | .20 | Departure in 10 s following 60 s of history, Brier |
| 146 | .25 | .40 | First of two turns in 30 s favours a specified side, four-way log loss |

For 146 distribute the remaining mass equally between opposite, tied
and neither. Identical conditional forecasts make this part cancel in
the gain, retain its probability. These are reduced matched tasks.
We grant pre-event state, arrival eligibility when resolved, a fixed
disagreement stratum for turns and no other variation. For each retained
training pair update pooled and separate condition probabilities with
half-success and half-failure smoothing. Only use encounters with at
least four retained pairs. Refit every setting. If the training contrast
is nonpositive or no training data remain, refuse the forecast. A test
group wins for strictly lower mean paired loss than pooled on retained
pairs by more than .001 nats, 2.5 squared ms, .001 Brier and .001 nats,
respectively. Use all 64 planned groups for a one-sided exact binomial
tail at one half, p=1 below 80% coverage. For power require the first
Holm step .05/4 even if others work. Count any false positive under the
complete null at this same cutoff. This checks the assumed sign null
in the stated generator only.

## Error interventions

For each pair independently apply a timing refusal, a signal loss, a
swap of condition roles and an onset refusal. Draws independent of truth.
Use the same opportunities for every change. Treat clock and path
uncertainty jointly. Reference assumptions are deliberately demanding.

* Timing refusal 29/101 using unresolved local orders in
  [T-3856](https://github.com/DenisSergeevitch/whales2human/pull/3856).
  A clock aid leaves 14/101 under the fixed-rate scenario.
* Loss 131/290 and role swap 60/290 borrow channel 4 failure and rival
  counts from [T-3872](https://github.com/DenisSergeevitch/whales2human/pull/3872).
  Those are planted triples from different conditions. The second
  independent channel squares the loss parameter. Common failures limit
  that assumption as [T-3854](https://github.com/DenisSergeevitch/whales2human/pull/3854)
  shows. Confirming role removes swaps.
* No onset refusal for the acoustic questions. For departure assume
  uniform separation across 10 s and refuse within 4.2 s of possible
  prior movement per [T-3913](https://github.com/DenisSergeevitch/whales2human/pull/3913).
  For turns refuse all except the 14/512 correct certificates in the
  three-second higher-drift, exact-bearing case of
  [T-3920](https://github.com/DenisSergeevitch/whales2human/pull/3920).
  A better alignment retains 496/512. Use half the departure guard as
  an illustrative improvement. These are imposed stresses. No parameter
  estimates the probability of a naturally missed call or a wrong whale.

Report clean and reference, remove each error alone, compare each aid,
combine all aids, and increase each single error from zero on an otherwise
clean panel over 0, .05, .10, .20, .30, .40, .50. Report the last
consecutive tolerable grid point starting at zero. Demand lower 95%
Wilson power bound ≥.80 and upper family null bound ≤.05. Give paired
power changes and Monte Carlo uncertainty. Keep failures.

## External sensitivities only

Repeat the combined aids separately with one of three stresses.
Omit the richest test encounter (tie by first index), inspired by the
sole sperm whale group in [Adriatic transfer](https://github.com/DenisSergeevitch/whales2human/pull/3866).
Add a 4/90 boundary loss scenario motivated by the 4.44 point change
on [Cabrera](https://github.com/DenisSergeevitch/whales2human/pull/3894).
For common background interference refuse one random group in ten
independently, an assumption motivated by residual peaks in the
[DOCC10 mask check](https://github.com/DenisSergeevitch/whales2human/pull/3898).
The missing CARI'MAM training labels cannot supply a rate. Retain all
planned denominators. Flag decision changes as conditional and show
the unmodified combined result. Verify direct losses against sufficient
statistics and enumerate the binomial cutoffs independently.
