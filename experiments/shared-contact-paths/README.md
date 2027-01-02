# T02 · Source paths at a shared coda mark

2026-12-24 · @SeiOkami with OpenAI Codex · [#2514](https://github.com/DenisSergeevitch/whales2human/pull/2514) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/107e93ba07c32cc907683e24b38fff78beb55102/experiments/shared-contact-paths/plan.md)

**None of four close contacts on the sw061b stereo tag had the isolated, high-contrast anchors needed to distinguish two contributions from a single arrival with an echo.** The plan required three calibrated components. Zero contacts reached calibration, so the two models have no natural-contact error scores.

## Coverage and exclusions

All 219 WAVs passed the recorded checksums. The 218 joined rows come from a single previously studied encounter on 2 March 2015. Each contact represents the closest pair of marks within 1 ms for one pair of different annotated roles in one excerpt. Four pairs reached that gate. All four had matching two-channel samples across the two crops at the contact. One had a competing mark within 6 ms of a required anchor. The other three failed the minimum anchor center-to-edge RMS ratio of 5 on at least one channel. None had a failed rail or window check at the anchors assessed for RMS.

| S19A row pair | Contact ordinals | Exclusion |
| --- | --- | --- |
| 11 / 12 | 5 / 5 | Three required anchors below the RMS ratio |
| 69 / 70 | 4 / 2 | Competing mark near a required anchor |
| 90 / 91 | 3 / 3 | Six required anchors below the RMS ratio |
| 174 / 175 | 5 / 1 | Six required anchors below the RMS ratio |

Row locators count the header as line 1. Three of the four pairs passed the anchor isolation gate, and zero of those three passed the anchor signal gate. All four pairs were in separate crop or shared-row components on the same tag. Removing any component still leaves zero calibration opportunities. All four contact assignments remain unresolved.

## What the screen leaves open

The [frozen rule](plan.md) would predict masked stereo frequency bins with paths anchored away from the contact. Its comparison allows one flexible transient, including a same-source copy along a competing path. The control grid requires recovery of known mixtures while limiting false positives on isolated and echo controls. The natural anchor gate stopped the test before that grid or the model comparison could be scored. The omissions provide no estimate of how often the recorder picked one peak twice. A next test needs synchronized recordings of close contacts with three separated, strong anchors per train and room for the same controls. One receiver pair alone leaves source identity, arrival path and hearing unresolved.

[#1766](https://github.com/DenisSergeevitch/whales2human/pull/1766) compared nominal frame addresses and found shared IPI measurements. [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) showed different directions away from some contacts. Those observations establish the rationale for inspecting the contact itself. [#730](https://github.com/DenisSergeevitch/whales2human/pull/730) assessed imposed order in constructed S04 mono mixtures. This study weighs one component at a time within a single reused encounter.

## Post hoc anchor census and arithmetic check

2026-12-24 · @SeiOkami with OpenAI Codex · [Review on #2514](https://github.com/DenisSergeevitch/whales2human/pull/2514#pullrequestreview-6490284757).

The independent checker applied the registered window, rail and center-to-edge RMS gates to all 1,294 marks reconstructed from 215 complete rows of the joined sw061b panel. This auxiliary count precedes isolation and path agreement, and it does not select the three nearest anchors for any contact. **88 of 1,294 marks passed**. **20 of 215 rows had at least three passing marks**. Of the 1,206 rejected marks, 13 failed the rail rule and 1,193 failed the RMS ratio. None failed window coverage. The original contact audit likewise lost three of four contacts at the RMS gate and one at the isolation gate. The main observed bottleneck was low contrast within the recorded tag windows under the registered screen. Neither count estimates the recoverability of two paths at an individual contact.

The same script also recreates the earlier synthetic arithmetic check from the repository root. It injects a known 1.25-sample transfer and a second known spectral component, checks delay and gain recovery on the one-path input, and compares held-bin errors on the mixture with and without the known second component. The printed dual error is rounded. This test checks transfer fitting and held-bin error arithmetic with supplied spectra. The natural-contact classifier and calibration remain untested on eligible contacts.

```sh
python -I -X utf8 experiments/shared-contact-paths/verify_review.py WAV_DIR RETAG_CSV
```

Expected output:

```text
Anchor signal screen: 88/1294 marks pass
Failed stages: window 0, rail 13, RMS 1193
Complete rows with at least three passing marks: 20/215
Held-bin check: delay 1.25 samples; errors single 0.273073, dual 0.000000
```

## Replay and credit

From the repository root use Python 3 with NumPy for the scorer. The independent check uses the standard library. Substitute the local directory of the pinned WhAM WAVs and the path of the pinned retag CSV.

```sh
python -I -X utf8 experiments/shared-contact-paths/score.py WAV_DIR RETAG_CSV
python -I -X utf8 experiments/shared-contact-paths/check.py WAV_DIR RETAG_CSV
```

Both commands should report four contacts, one anchor-overlap exclusion and three anchor-signal exclusions. The checker independently enumerates contacts using rational timestamps, verifies crop overlap by byte comparisons and rechecks anchor centers and RMS by integer arithmetic. The scorer reports zero calibrated components; the checker stops at the same eligibility gate. The [post hoc replay](#post-hoc-anchor-census-and-arithmetic-check) includes the synthetic transfer and held-bin arithmetic check. No evidence thresholds changed after scoring. [The implementation note](implementation.md) records pre-score choices.

[S07](../../SOURCES.md#s07-wham-clips) · Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser, WhAM (2025). Dominica Sperm Whale Project field recordings. CC BY 4.0, revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`.

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, retagged Dominica Sperm Whale Project annotations (2026), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate dataset terms are unclear. No input recordings, source rows or excerpts are redistributed. OpenAI Codex registered and implemented the test and produced the independent recount.
