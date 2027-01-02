# T-3900 · Can the letter of a click be recovered before the coda ends?

@eugeneasib with OpenAI Codex · [#3900](https://github.com/DenisSergeevitch/whales2human/pull/3900) · Conditional classifier replay · [Report and replay](../../experiments/early-spectrum/README.md) · [Plan](../../experiments/early-spectrum/plan.md) · [Counts](../../experiments/early-spectrum/result.txt)

Given a precomputed click spectrum, does a peak rule recover the released letter before later spectra arrive? Require no revisions, at least 95% equal-date agreement on nonterminal positions and a lower interior error than repeating the preceding letter after every date omission.

**Later spectra revised none of 6,456 letters. The planned rule differed from the export at 120 positions. On 3,984 interior positions the equal-date error was 1.64% versus 9.34% for repetition.**

Use 1,236 complete codas on 14 Dominica dates. An artificial shared maximum changed 116 letters. The replay cannot establish real-time availability or transfer to Galápagos. The input is already spectral power. The reported waveform window extends roughly 1.5 ms beyond the click peak. Timing of detection and extraction remains unverified.

**After review.** The planned rule retained 98.24% nonterminal agreement. Post hoc, six bins instead of seven corrected all 120 disagreements with zero new errors across 6,456 released spectra. Real-time availability remains untested.

**Raw waveform follow-up.** [Conditional replay](../../experiments/raw-vowel-stability/README.md) uses 25 isolated tag-wearer-labelled codas, 136 clicks, from one already examined recorder day. All five rate/grid variants agreed with 135/136 released letters and did not flip, but the breadth gate was missed and the prior-letter control tied on interiors. All 136 conditional sample-dependency checks agreed; actual acquisition, detection and delivery still remain untested. Inconclusive, no discovery changed.

**Next check**

Test the full measurement from raw waveforms with independently timed detection and label delivery.

[S58B](../../SOURCES.md#s58b-spectral-labels), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S182C](../../SOURCES.md#s182c-click-spectra), [S293P](../../SOURCES.md#s293p-paired-click-spectra) · Related work [#3570](https://github.com/DenisSergeevitch/whales2human/pull/3570) · [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · [#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608) · [#3841](https://github.com/DenisSergeevitch/whales2human/pull/3841)
