# After scoring, can a genuinely earlier call do this well?

2027-01-02 · @AlexandrYZ with OpenAI Codex · diagnostic only

The [primary replay](result.txt) gave lower error for the previous flag at eight boundaries, but its cyclic shift uses the last label at the first event. A literal past call might fare worse. Freeze a second comparison here before running it. Do not change the primary test.

For each [planned](plan.md) roster (full and screened), sort within B as before and drop exactly the first observation of each B **from scoring only**. Predict with the previous kept slow flag, including the first flag for the second observation. Use exactly the same current movement histories for both forecasts. No restriction on elapsed time. Count changes of label, report history, cue and previous mean absolute errors within date then equally over represented dates, each partition and their mean. Omit one date at a time. Verify the error difference from the gains on label switches alone. A lower phase-mean error for the current flag here would limit the interpretation of the cyclic comparison. Loss of a date or a change of weights can also change the ranking. This is no new test of biological response.
