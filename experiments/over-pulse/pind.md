# Agreement drops one correct gap split and neither error

The [independent extrema check](pind-plan.md) uses all 670 held views. Each cell gives exact and false counts in that order. Subtract their sum from 670 for withheld decisions.

| Rule | Local | One feasible peer | Both issue | Same partition | One feasible peer with pooled lag |
|---|---:|---:|---:|---:|---:|
| Gap | 30 / 67 | 13 / 2 | 13 / 2 | 12 / 2 | 12 / 2 |
| Timing | 32 / 93 | 15 / 6 | 15 / 6 | 14 / 6 | 14 / 6 |
| Pulse | 31 / 38 | 8 / 16 | 4 / 8 | 4 / 0 | 7 / 16 |

Requiring agreement loses one confirmed correct gap split on sw119. Both remaining gap errors are unconfirmed. Omitting sw091 leaves 3/4 exact among issued, omitting sw119 leaves 9/10. Neither other date contributes a final split. Pulse agreement removes eight false dual issues but retains just four correct views, two on each contributing date, all confirmed. Repeated views can share events. The pooled lag gives the same final counts. Neither five-second shift yields a unique peer under either lag rule.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired four gap errors remain, and two of them are confirmed: the two tags' views of one overlapping pair of 1 April 2015. Omitting sw119 then leaves 9/12 exact. Agreement still drops one correct gap split and no error.

Run `python -IB experiments/over-pulse/pind.py /path/to/retagged.csv` with [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project recordings. [#3479](../hear-overlap-crossview/run.py) verifies the digest and estimates offsets. [The replay](pind.py) checks both closed lag boundaries and prints date, omission and confirmation breakdowns. It tests agreement with annotations on reused dates. Independent waveform measurements are still needed.
