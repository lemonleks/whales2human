# How accurate would calibration have to be?

T-4005 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

After seeing the first finite-list run (21 vs 896 hits at 50,000,
change fraction 2/3). This exploratory follow-up asks whether
learning the rows from finite audits loses that advantage. No
adjustments to the first comparison.

Use the same 1,000 main-scenario lists of 50,000 recorded marks.
Replay the initial random stream through that cell, including
the earlier lengths. As a deliberately favourable benchmark add
a separate sample of correctly labelled *retained* events from
each state, representative of recordings in that state. For each
audit size 25, 100, 400, 1600 per state, in that order, draw
1,000 independent multinomial vectors per row (low left-only row
first, then high), from one new NumPy PCG64 stream seeded 4005.
Use the raw row proportions as if known, no smoothing, the
[known-row rule](estimator.md) with nonpositive left-only contrast
giving abstention. Count abstentions and hits among all 1,000 at
the original tolerance. Ask if at least 800 lists succeed at
any of these audit sizes. Give paired differences to exact
calibration, with MC SE of those differences across independent
lists. Also check two systematic failures in the population limit.
Use exact symmetric rows mixed 10% and 25% with the opposite row
as if correct (equal frequencies, label errors independent of
the mark given the state). Show the change estimate or rejection
from exact first and second moments. Keep the Markov and independent
detection assumptions for the truth. A comparison of designs
in this scenario, no real subtotals selected or labels available.
