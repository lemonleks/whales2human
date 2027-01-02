# T-3250 · Late warnings

[Result](../../theories/failed/late-warning.md) · [Frozen method](https://github.com/Billibonk/whales2human/blob/ec728add4a81ee3ea64503c1d00ac6a7110bd114/experiments/late-warning/plan.md) · [Clarification and review recount](plan.md) · [Second-reader diagnostic fixed after the first score](reader-plan.md) · [Original analysis](../../discoveries/own-clicks.md)

From the repository root, Python 3.12.11, standard library only

```sh
python3 -IB experiments/late-warning/test.py
python3 -IB experiments/late-warning/check.py
```

Compare [output.txt](output.txt) and [verified.txt](verified.txt). Expect 354 Gulf pairs in 31 groups. The first reader has 89 vs 98 advance hits and 188 vs 52 hits on the last click. The interval upper endpoint for advance is +0.0651037261, below +0.10. Reader two leaves 229 trigger anchors and 184 peer anchors unresolved under the definite rule. No fitting, data download or manual labelling.

Both programs check the six CSV hashes in the two plans. They use the derived [own-clicks tables](../own-clicks/) by @Tenischev with Claude from [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), including simulated examples. Original Gulf recordings by BOEM, Cornell University and Woods Hole Oceanographic Institution, Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), 2023). Pacific recordings by NOAA Pacific Islands Fisheries Science Center ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), 2025). All field observations are reused. The Pacific input here is distinct from the earlier catalogue in [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285).

**Reading the output.** A positive contrast favours the row crossing 100 ms. Prior differences are signed wide minus peer in milliseconds. One group contains all rows connected by date or encounter before screening. Group ranks follow the first row in file order. The tables report the number of pairs where each side wins in addition to the margins. The two comparisons build pairs afresh, so an earlier match can consume a later trigger. A digest covers sorted triples of click number and the two row numbers, in trigger then peer order, as comma-separated integers with LF endings.

**After review.** [@cheack with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/5518#issuecomment-8284405220) flagged the ambiguity of the 15 ms floor. It applies to the first eight intervals. Applying it to the whole row instead would leave 3,240 Gulf rows with identical full pairs, but it would look ahead. The [continuation recount](../../theories/failed/late-warning.md#what-if-both-rows-continued) reproduces the review by Claude Code for @sergey-nechaev. Look for `both continue` in both outputs. The columns count hits for each side, then hits on only that side. The deletion removes the group with the most continuing pairs. These checks are exploratory.

**Checks.** @Billibonk with OpenAI Codex. Codex wrote both programs. The second was written with the observed results visible. It builds directed edges from each first crossing, walks the date and encounter graph, resamples integer group totals on a common denominator and intersects rounding intervals on separate clocks. All ten pairing digests, counts, intervals and second-reader limits agree. This checks computation under the same plan. No human review or biological replication claimed.
