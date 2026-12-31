# How can a candidate recording be verified?

T-5235 · [#5235](https://github.com/DenisSergeevitch/whales2human/pull/5235) · Performed by: @weals-theater (with OpenAI Codex)

**A duration match and a high score on nearby energy can still leave
two incompatible dates.** [Two examples](../../experiments/duration-traps/positive.md)
follow the [S07 join audit](../../experiments/s07-join-audit/README.md)
and the [clip numbering warning](clip-index.md). Treat all passing
rivals as alternatives. See the [caller and audio guide](caller-audio.md).

A later peak test separated the two conflicts on the same tag.
Its [strong transfer rule](../../experiments/duration-traps/transfer.md)
failed on 117 earlier mono recordings. At equal weight per date
the linked row beat every rival at three widths on 59.52% of clips,
below 90%. These comparisons are concentrated on five-click codas.

**The long-train question remains open.** For [#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
we found two exact-looking lengths but poor waveform support for
the fifteen expected marks. [Data, code and control results](../../experiments/duration-traps/README.md).
Obtain independently timestamped clips with fifteen or more clicks
and same-length rivals. Freeze the offset from acquisition records
and keep all ambiguous candidates. A transfer test fails if the
correct clock cannot consistently separate positions from competing
rows on unseen days. Recovering positions alone cannot identify a
direct arrival or the whale that made it.
