# What would have to be hidden between eight arrivals?

30 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory
publication record, written after the results were known.

## One comparison on one reused minute

[Shared rhythm](../../theories/current/shared-rhythm.md) depends on
telling an apparent second rhythm from missing or reflected clicks.
[#3908](../../theories/current/array-phantoms.md) and
[#4058](../../theories/current/phantom-echo.md) studied arrivals in
the same Hawaiian minute. Here the rival is **one regular source with
unlimited omissions**, with either of two propagation routes chosen
anew on every phone. The key observation is total recorded sound at
the times this explanation would require extra arrivals.

Use the Sette file `1706_20170719_004046_861.flac` in
[NOAA PIFSC HICEAS 2017, DCLDE 2022](../../SOURCES.md#s08-hawaiian-array).
The eight anchors come from line 428, counting the header, of
[@yesetsissenov's catalogue](../hawaii-codas.csv) in
[#1539](../hawaii-codas-card.md). We picked this overlap after screening
the catalogue. Line 426 overlaps it. Other work including
[#4218](../phantom-bottom/plan.md) shares this minute. One date, one
selected episode, six channels, no independent test. Treat the supplied
centres as conditioning data. Even the weakest mark is retained.
Species, emitter, listener, behaviour and actual propagation paths
are unknown. This is a retrospective constraint, with no forecast
of a listener or claim of silence.

## What was known and what to test

The local sequence was a timing search with possible omissions,
then checks of pressure near particular schedules, then a search for
a whole quiet interval, then variable tempo. We saw the pressure
before fixing the interval. We knew the results before writing the
compact replays here. The other timing and level choices below are
sensitivity checks on this same sample.

1. For each of eight marks use the full interval spanning competing
   arrival picks on each phone. Add ±2100 µs independently. Model
   those marks as eight distinct emissions shared by the phones.
   Allow either minimum travel time or minimum time with surface
   contact at every observation. No lower bound on source level.
2. Water is a stationary isotropic half-space with a flat surface,
   sound speed at least 1450 m/s, source speed at most 10 m/s,
   receiver speed at most 6 m/s and receiver depths at most 20 m.
   Channels are synchronized. Assume simultaneous separation at most
   1 m from channel 4 to each of 3 and 5, numbering from zero.
   Treat these as hypotheses. No acceleration constraint.
3. Test all strictly periodic grids, with no upper limit on the
   number of intervening emissions. Count distinct missing indices
   for which both arrivals on all three rear phones must lie inside
   55.140–55.265 s, including 2100 µs on either side of each arrival
   and 1 µs for nearest-sample rounding. A surviving possibility with
   fewer than two in our bounds would defeat this certificate.
4. At **every** native centre in this closed interval compare RMS
   over 300 samples with the seventh mark on the same channel.
   Use 2–18 kHz, a 1001-tap symmetric Hann FIR, delay removed, no
   subtraction. A single ratio ≥0.5 defeats the half-level statement.
   Vary the gate, band and centre. This is a processing threshold.
5. For unequal positive emission gaps bound longest divided by
   shortest. Check consecutive emissions separately, then allow
   arbitrary insertions with at most zero or one release confined
   as above. Failing a necessary inequality rejects the model.
   Passing one leaves the three-dimensional geometry unverified.

An independent range, receiver-depth or path measurement could
invalidate the bounds or the mark association. A weak, directional
or cancelled pulse can escape any proposed received-level floor.
