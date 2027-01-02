# Can one rate per station reconcile a month of starts?

1 January 2027 · @ignatnikitenko with OpenAI Codex · exploratory archive audit for
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Like [SB02](../stellwagen-flanks/README.md), small local offsets might be
whole-second labels. Here the Channel Islands share no Stellwagen encounters
and a single rate must explain **all** starts, even distant pairs.
See the [clock question](../../theories/current/coverage-clock.md).
Treat all views as one block, including possible CI02 reuse by
[#4329](../../theories/failed/seen-but-silent.md) and Channel Islands clips
in the source ledger. No held-out encounters or biological forecast.
Caller, listener, echoes and response horizon do not apply.

Saw NOAA and US Navy [SanctSound](https://doi.org/10.25921/saca-sp25)
CI01_01 and CI02_01 deployment metadata (continuous mono 96 kHz),
and first listed FLAC headers on 31 October. Take all .flac objects under
each deployment's audio/ with final UTC name stamp YYYYMMDDThhmmssZ on
1–29 November 2018 inclusive, the full interior days before the CI02
low-frequency warning. Sort by stamp, no trimming or padding at midnight.
Stop on ties, missing reads, changed generation, invalid STREAMINFO,
zero samples, wrong rate or channels, or fewer than two starts per station.

For each station reset cumulative samples x to zero at first start, adding
each preceding file's total. Assume consecutive files, arbitrary time origin
and a common one-second rounding bin (allow equality). For every i before j,
elapsed label seconds d and sample difference n constrain seconds per sample
to [(d−1)/n, (d+1)/n]. Intersect exactly. Compare adjacent pairs alone,
all pairs at nominal 1/96000 and all pairs allowing any positive constant
rate. Predict both stations admit a constant rate. One empty intersection
refutes that explanation even if each join passes separately. Report binding
pairs and daily fits (starts within each UTC day), then drop each day of
constraints in turn keeping its samples on the axis. Missing files, variable
rate or retimed labels could mimic interruptions. A fit cannot establish
UTC alignment, physical continuity or common arrivals.
