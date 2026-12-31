# Does the clock alternative survive all 15 target marks?

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

After the [single anchor test](jump-plan.md) gave a lower bound of
183.706 ms at 20 m, 50 ppm and a two-constant example at 187.975 ms.
Those checks constrained only one of the disputed clicks. The other
14 could contradict the example. We already know the shifted match
fits without a jump and found that shift after inspecting the data.

Keep the same 43 votes, including the three excluded parent rows
in neither pool. Keep the two repairs, 500 ms limit, both rules on
splitting B rows and the full grid of settings in the single anchor
plan. In addition require **every** B0…14 on 2452 to pair in order
with distinct marks among A0…15 on 2164. Enumerate all 16 choices
of which A to leave unpaired. No further omissions or substitutions.
Omitting A0 gives the suggested shift. All other choices keep A0/B0.
These are restricted competitors, not every possible assignment.

Intersect target intervals on each side before testing the background
rows. Report feasible omissions and minimum absolute step by omission
and cut rule, including no step, and a cut and offsets if feasible.
Predict that an immediate change between B0 and B1 might rescue
omission of A1 and that keeping rows intact will be more restrictive.
Cross-check the primary and constant cases by independent contact
enumeration. Stop on disagreement. At nonzero drift the screen
still relaxes common clock consistency. Recheck any primary minimum
for A0/B0 directly with constant corrections and with common linear
drift at each of the two signed endpoints of the rate range, holding
the minimizing cut and offsets fixed. Record if none works. At zero
drift check every proposed solution directly. A timing witness says
nothing about an actual step, acoustic correspondence or listener.
