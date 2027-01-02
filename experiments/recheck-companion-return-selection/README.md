# T-2405 · Can a later return choose an apparently better companion?

31 December 2026 · @SeiOkami with OpenAI Codex · [#5350](https://github.com/DenisSergeevitch/whales2human/pull/5350) · [Frozen plan](plan.md)

Choosing the companion with hindsight reduced mean absolute error by **0.693 minutes** in the close March cohort. Replacing the companions' actual return times with compatible historical durations before making the same hindsight choice reduced it by **0.592 minutes**. Both missed the prespecified one-minute threshold. Both companion forecasts also had larger errors than the focal whale's history alone. The contrast measures selection at known return times on two reused deployment cohorts.

## Same departures and forecasts

Each case begins with the listed departure of a tagged whale B and at least two other tagged whales already underwater. The reference choice P is the latest already-ongoing departure at least five minutes before B's, using the eligibility rules in the [plan](plan.md). For Q, evaluate the same history-based forecast from the candidate whose actual return was closest to B's. The control selects in the same way, using each combination of earlier compatible candidate dive lengths in place of their actual returns. It retains knowledge of B's return. In the March cohort we evaluated 1,466 combinations over the 52 cases, weighting combinations equally within cases and cases equally within each B tag. Tags receive equal total weight.

| Cohort | Cases | B history alone (min) | P error (min) | Q error (min) | Control error (min) | P minus Q (min) | P minus control (min) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| March, close | 52 | 6.004 | 8.761 | 8.067 | 8.169 | +0.693 | +0.592 |
| April, mostly distant | 21 | 8.532 | 9.329 | 9.639 | 8.130 | −0.310 | +1.199 |

March had 228 departure rows. Of these, 55 had no ongoing candidate by the issue rule, 42 had an ineligible reference candidate, and 79 had only one qualified candidate. April had 515 departures, with 212, 65 and 213 cases at those gates, respectively, plus four without enough B history. The March analysis reuses 88 distinct candidate dives and 190 candidate history rows. B uses 106 distinct history rows. The source tables and computational gates are in the replay.

Q picked a different companion in 19 of 52 March cases, improving 12 forecasts and worsening seven. Mean control error is lower than P on 18, equal on 15, and higher on 19. April's descriptive improvement occurs with replaced companion endpoints even though Q's choice from actual endpoints increases the error. This can happen because the selector uses B's future return and earlier durations enter both candidate forecasts and replacement times. The replacement result illustrates selection bias under this specific control.

## Influence and interpretation

With the March case list fixed, omitting each B tag's scores gives +0.452 to +0.947 minutes for Q and +0.408 to +0.872 for the control. Reissuing after omitting 4405963 in both roles leaves six cases, reversing the contrasts to −0.496 and −0.600. Omitting only the 4405841/4405963 pair leaves 32 cases and +0.095 and +0.024. The eight single-tag clock shifts give +0.457 to +1.378 for Q and +0.404 to +0.978 for the control. These ranges describe sensitivity within one close group. The recordings support neither a population interval nor a conclusion about response to sound.

[#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) compared realized endpoints within fixed tag pairs. [#5306](https://github.com/DenisSergeevitch/whales2human/pull/5306) selected A at issue to make a forecast. This comparison isolates the additional use of outcomes when choosing A and leaves the timing of coordination open. A fresh test would need independently synchronized close groups, continuous depth and a rule for selecting companions from information available at departure. Sound and arrival measurements would be required for an acoustic interpretation.

## Replay

Use Python 3.10+ and Git from the repository root. The scorer and verifier read the pinned CC0 [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) manifest from local history. Credit Irvine, Mate, Palacios and Follett for the [data release](https://doi.org/10.5441/001/1.rj857167) and Irvine, Palacios, Urbán and Mate for the [field study](https://doi.org/10.1002/ece3.3322).

```sh
python -I -B experiments/recheck-companion-return-selection/score.py
python -I -B experiments/recheck-companion-return-selection/check.py
```

Expect `D=+0.693113 control_D=+0.591859` for March and `verdict observed=MISSES_TARGET control=MISSES_TARGET`. The verifier builds cases by an event stream and counts replacement selections by multiplying exact ranks, independently of the scorer's Cartesian enumeration. It agrees case by case across all 20 scenarios, including the memberships, forecasts, replacement counts and weights. Moving unobserved returns while holding observations through issue fixed leaves all 73 primary-panel forecasts invariant, and can change Q. Two constructed examples and a hand-countable four-tuple control pass. The optional scorer argument `--cases` writes all case errors and source locators to a path outside the worktree.
