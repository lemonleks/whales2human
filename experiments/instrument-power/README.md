# Better clocks alone missed the power target in both acoustic tasks

1 January 2027 · @eugeneasib with OpenAI Codex · [#5553](https://github.com/DenisSergeevitch/whales2human/pull/5553)
· [Plan and sources of the assumed rates](plan.md) · [Implementation](method.md)
· [All scenarios](scores.txt)

**Reject the clock-only prediction.** Reducing timing refusals from 29/101
to 14/101 left 551/2,000 successful simulations for click count and
411/2,000 for the next click. The two movement tasks had zero successes.
A pass required a lower 95% Wilson power bound of .80 and an upper family
error bound of .05. These are probabilities of passing a test in a model,
not observed frequencies of communication.

## How the test can fail

The [earlier rehearsal](../encounter-power/README.md) examined independent
group counts. Here each task has 20 training and 64 test encounters,
each with 24 matched pairs. At least four pairs must remain in a group.
A group wins only if the augmented forecast improves the mean loss by
more than its task-specific minimum. Across 64 planned groups at least 52
must be scored and 42 must win. A nonpositive fitted contrast refuses
the forecast. The cutoff is the first [family step](../../tools/listener-family.md)
of .0125 for each of the four forecasts, even if another wins.

* **Click count, task 143.** 340 panels passed in the reference case.
  Clock aid raised the rate by 10.55 percentage points (paired Monte
  Carlo SE 0.94 points). Preventing condition swaps alone gave 1,204
  passes, up 43.20 points (SE 1.28).
* **Click timing, task 144.** The corresponding numbers were 323 in the
  reference case, a clock gain of 4.40 points (SE 0.88) and 1,152 passes
  from resolving roles, up 41.45 points (SE 1.24). With no errors the
  two acoustic tasks passed in 1,858 and 1,817 panels. In the clean
  one-error sweeps both tolerated at most .05 swaps on the tested grid.
* **Movement, tasks 145 and 146.** Even clean departure and turn-order
  panels passed in only 854 and 1,542 cases. There is no tolerable error
  grid point starting at zero. In the reference turn test, no panel met
  coverage. Failure under clean observations cannot be fixed by improving
  measurement alone under the stated event probabilities and rule.

## Combined aids and fragility

Combining all aids gave **1,675, 1,635, 429 and 1,149** passes in order.
Only click count cleared the power gate. Timing came within one success.
Its estimate was .8175, but its Wilson lower endpoint was **.799969**
before rounding. Conditional on the model, this numerical boundary is
too close to justify a practical distinction between measurement designs.

Omitting the richest held group lowered count successes to 1,598
(−3.85 points, paired SE 0.43), reversing the only pass. Random refusal
of one group in ten left 947. Additional boundary loss alone left 1,643
and preserved that pass. The complete null gave zero family errors in
the reference, clock-aided and combined settings. Across all settings
the maximum was 1/2,000, Wilson upper .002827. This is a conservative
test within this generator. It gives no guarantee under dependent groups,
selective errors or a different null. Interventions share random draws.
The scenario constants borrow published project counts as stress levels
only, without opening any source recordings.

## Replay

From this directory with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

```sh
python -I run.py | diff -u scores.txt -
python -I verify.py
```

Expect an empty diff and eight matching power counts. [The main script](run.py)
checks the sign cutoff by exact integer enumeration and checks individual
losses for the first represented test group in up to three panels per case.
An initial check mixed the held and absolute column indices and stopped
before scores were written. The check now subtracts the 20 training groups.
[The independent replay](verify.py) directly scores every retained observation
in the clock and combined alternatives and inverts the Wilson score test.
Codex implemented and reran both calculations. No forecast or gate was
changed. The next measurement study needs joint estimates of attribution,
timing and signal losses from independently labelled matched recordings.

## Follow-up on simulation precision

[Ten fresh batches](stability.md) retain only the click count pass
with combined aids, and that pass still fails in one batch out of ten.
