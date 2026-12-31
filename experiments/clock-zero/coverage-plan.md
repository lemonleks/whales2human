# Does the documented WhAM crosswalk cover the closest triple?

T-1268 · 31 December 2026 · @Billibonk with OpenAI Codex

Follow-up fixed after learning the minimum was 21.9 ms on 2 March
2015. Only aggregate deviations were examined. The project already
[linked 218 stereo crops](../../theories/current/caller-audio.md#which-public-audio-can-be-joined-to-labels)
to original S19A CSV lines 2 through 219 inclusive, header line 1.
The project order is first REC appearance, Whale and line, using clips
1204–1422 except 1390. Only set membership is needed. This is a derived
link to [S07](../../SOURCES.md#s07-wham-clips), Paradise et al. (2025),
DSWP recordings, CC BY 4.0, version a2e5d6dd02fc60343e1288c33314e14e8b7aa5be.

Keep exactly the prior plan, S19A digest and 17 triples. Count how many
of the three B rows are in that range for every triple, for 2 March
alone, and for all triples attaining the smallest absolute residual.
Require all three for the closest case to qualify for a waveform audit.
Any missing row prevents that proposed check under this crosswalk. Give
the closest absolute deviation among fully linked triples if any.
Compare both inventory reconstructions before reporting. No additional
link search, clips, signal processing or reserved outcomes. Even full
membership would not supply independent onset picks or a continuous
clock. Separate crops may inherit the annotation times being tested.

Run python3 -IB experiments/clock-zero/coverage.py S19A.csv from the root.
