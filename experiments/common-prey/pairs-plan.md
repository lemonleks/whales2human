# Can reuse of a target minute change the hunting forecast?

T-5551 · [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)
· 1 January 2027 · @eugeneasib with OpenAI Codex

The [field replay](field.md) disclosed 11,082 directed forecasts
but only 8,001 distinct B minutes. In two three-tag blocks the
same B minute can enter with two different partners. The pooled
training counts then give extra weight to these minutes. Both
original block-average gains were small and became negative
when 2005 was removed. These results are known. This follow-up
is retrospective and has no independent encounter.

Keep the [field rules](field-plan.md), [baseline reader](field.py)
and seven deployment blocks fixed. Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute
coverage and [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
buzz starts. Keep both directions of one unordered pair per block.
In 2005 199abc choose one of ab, ac or bc. In 2019 254a with 255bc
choose one of the three pairs in tag order. Cross all choices,
retaining the five two-tag blocks unchanged. Check that no B minute
is repeated within any panel. This removes one source of reuse and
also changes available minutes and partner identities.

For each panel, refit on the other blocks for every held block.
Score B's next-minute buzz using the original binary history with
and without A's current flag, once without depth and once with the
100 m proximity indicator in both fits. Keep the original smoothing,
fallback below five observations per cue level, and equal weight
for the two directions and then for each block. Report unsplit
minus split Brier loss, counts of improved blocks and fallbacks.

Remove each block from both training and scoring and repeat.
In particular, after excluding 2005, keep each of the three
remaining choices once and repeat all further one-block deletions.
Deduplicate identical panels when a three-tag block is omitted.
Give the full range and number of positive gains, with a robust
positive sign only if the minimum exceeds zero. Check all scores
against a second reconstruction with integer UTC minutes and
rational probabilities. Abstain on missing directions, repeated
targets or failed checks. These are selection bounds. They are
neither independent trials nor evidence of hearing, shared prey,
feeding success or a behavioral response.
