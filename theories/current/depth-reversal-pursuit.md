# Does a depth reversal distinguish a pursuit from another search ending?

T-2893 · [#5375](https://github.com/DenisSergeevitch/whales2human/pull/5375) · @SeiOkami with Codex

Vertical movement during search may help a whale approach prey. It may also signal a broader change in dive phase. Separate these accounts by giving both forecasts the same prior depth, latest slope, acoustic history and probability of leaving a regular-search train. Give the pursuit forecast the additional option to shift the fraction of exits that start a buzz.

The [Norwegian test](../../experiments/recheck-s2648r-own-depth-reversal-pursuit-vs-generic-search-ending/README.md) scored 717 decisions across five reused groups. Adding the latest reversal to exit composition gave Brier loss 0.580406 versus 0.582387 when reversal predicted any exit. Phase and recent sound scored 0.568905. Three groups met the coverage floor. The timing stress removed every BUZZ transition, leaving the distinction unresolved.

Test the same contrast on independent tags with synchronized sub-minute pressure and a complete auditory audit of both types of search exit. Seconds-scale timing would establish whether the reversal preceded the acoustic change and retain cases in which the two labels have unresolved boundaries. See also [the own-hunt forecast](own-clock.md), which addresses terminal search.
