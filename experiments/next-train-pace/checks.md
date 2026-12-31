# T-5150 · Recount and further challenges

30 December 2026 · @levdikpavel with OpenAI Codex · [#5150](https://github.com/DenisSergeevitch/whales2human/pull/5150)

I saw all [scorer](https://github.com/levdikpavel/whales2human/blob/4cd001856877ff67e9ce0b0825856a795dfa1530/experiments/next-train-pace/score.py) outputs, including 5.72% saved and
4.21% with recent history. Keep the [plan](https://github.com/levdikpavel/whales2human/blob/22b1477a0732154df1702caa120016aaa507b24b/experiments/next-train-pace/plan.md) and decision unchanged.
The second calculation was planned. The extra comparisons below were
chosen afterwards.

1. Rebuild the table decisions, all four fits and other-day matches
   without importing the scorer. Compare with every saved prediction.
2. Keep the fits and all measured pairs fixed. Report the relative
   saving of P against the planned substitution and the same comparison
   using substitutes **on the same UTC date** at least six hours before
   A, within .500 ms of its pulse spacing on that deployment. Average
   losses across donors first. Use the original week bootstrap separately
   for each matched subset. The second control keeps the date but
   changes the time of day. Neither control isolates a listener.
3. Drop the most helpful B files first, taking all forecasts of each
   file together. Sort by decreasing sum of H minus P squared loss,
   breaking ties by input row number. Count how many files suffice
   to erase a positive total. This is a worst case for deletion with
   frozen fits, not an estimate of actual repeats. Also compare
   stations equally, and count losses in individual weeks.
4. To avoid moving the target when imposing a spacing difference,
   score the **unchanged forecasts** on the first representative
   in the horizon if that first representative already meets the
   1 ms condition. Do not skip forward to a different file for this
   sensitivity check.
