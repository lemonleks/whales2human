# T-4005 · What would a reviewer have to mark in a gap?

Performed by: @weals-theater with OpenAI Codex

Post-score design question after the coverage counterexample and the calibration exercise. Reuse the same stationary model, with arbitrary same-visit dependence and known population law of ordered retained marks. Assume an independent audit samples recorded edges at random. For each audited edge the reviewer knows if at least one true start intervened. They need not count the starts or know either state. This asks for a way out of the ambiguity in this PR. No new observations.

Prediction before the examples: keeping this one bit **linked to the preceding detection pattern** identifies true switching under the stated full-rank conditions. Try to prove or disprove it by writing the probability of immediate detection in each state, then eliminating the unknown transition. Check the inverse by direct forward generation from rational chains including asymmetric detection and transition, state swaps and the endpoints of the original 50% example. If different true fractions can agree on all audited summaries, report the failure.

Ask separately whether losing the link can matter. Look for distinct laws with the same unconditional fraction of adjacent edges and the same original observed mark strings. Do not require equal pooled coverage in this additional search. Check how a single percentage point of absolute error in a pattern-specific audit probability can affect the symmetric example, holding the mark law fixed. Compare non-differential error with pattern-dependent error. Give the calculation, restrictions and commands. No inference about audit availability, actual caller, detection independence or whale behaviour.
