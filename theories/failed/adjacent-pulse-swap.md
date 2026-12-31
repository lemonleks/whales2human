# Can printed pulse spacings distinguish adjacent clicks?

T-5231 · [#5231](https://github.com/DenisSergeevitch/whales2human/pull/5231) · Performed by: @weals-theater (with OpenAI Codex)

**Retire the broad rule in the [plan](../../experiments/pulse-order/plan.md).**
If a spacing reliably singles out its click, swapping two spacings
within a coda should lower their joint waveform score. The listed order
had to score at least 60% and beat the same test on earlier sound
by at least ten percentage points on both channels.

On 277 eligible adjacent pairs labelled nonfocal on 2 March 2015,
the two gains were 2.17 and 8.19 points. Even after removing equal
lags the order scores stayed below 60%. [Results, alternative
comparisons and replay](../../experiments/pulse-order/README.md).

A weak order test can coexist with stable coda averages
([T-4095](../../experiments/ipi-order/README.md)) and a useful median
([T-5018](../../experiments/pulse-repair/README.md)). We did not have
the annotation algorithm, and another way to extract a pulse could
perform differently. See the [caller and audio guide](../current/caller-audio.md).

For [#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223), neither a small lag difference nor doubling
a short reading is sufficient to assign a direct arrival. That example
needs the actual 31 March recordings. A new discrimination test needs
a second date, a separate annotation of pulse peaks made without
the supplied IPI and a check for reflections before scoring.
