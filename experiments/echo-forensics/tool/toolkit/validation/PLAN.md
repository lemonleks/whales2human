# Prospective checks for local release 0.6

Written before reading new survey times, profiles or click audio. Metadata, repository configuration, published studies and prior toolkit results were already known. This local hash is a change detector, not an independently timestamped registration.

## Sound speed

Use both SAGA sample campaigns from GARPOS 062b30c6267c73d65759f7c845ba7df30e405ffb. Use every readable initial campaign at MYGI and TOS2 in Zenodo 3993912. Never use postfit coordinates or residuals. Use initial transponder coordinates, vessel positions and antenna offsets corrected for attitude at transmission and reception, plus each campaign's supplied profile. Record excluded rows. Skip source-flagged or invalid shots. Order by transmission time, put the earliest quarter in calibration, and withhold the rest including ties at the boundary from fitting. Require at least 40 usable rows per campaign.

Fit one multiplicative speed correction from the median ratio of predicted to observed two-leg travel time in calibration only. Also fit a constant-speed model from 1500 m/s. Reject implausible scales outside 0.95 to 1.05. No optimization on held-out rows. Report the fixed 1500 m/s, calibrated constant, native profile, calibrated profile and calibration-only no-change baseline (native profile). Primary metric is median absolute time error on the later shots in ms. Also report 90th percentile. Campaigns count equally at each site. Improvement over the supplied profile requires lower median campaign error at two or more sites and improvement in a majority of campaigns across sites. Report failures and keep calibration opt-in regardless. Geometry errors can be absorbed into the fitted scalar. These are repeat-path checks, not whale locations or an independent survey of transponder positions.

## Pulse verification

Freeze the following on development material. Test original, unmodified recordings from Adam-Blf/sperm-whale-click-detection at both HYDRO7 and HYDRO8 if present. Use the first channel. Extract sharp peaks after filtering 3–20 kHz (upper limit 0.45 times sample rate). Retain peaks separated by 30 ms above 12 times median absolute filtered amplitude. Limit to 60 strongest per nonoverlapping 30 s block. Require 12 usable clicks, valid samples 50 ms on both sides and no competing detected click within 20 ms of the shifted controls. Match the 2–10 ms ensemble cepstral estimate and median envelope peak to 0.15 ms, require odd/even cepstral estimates within 0.15 ms of the full estimate and reject a matching peak on either ±50 ms control. Report agreement, rejection and abstention, never accuracy without independent spacings. Replay the prior S07 and Bahamas observations as development only.

Independently test known planted gaps on 200 pulse groups and 200 no-copy groups drawn with seed 710402, each with 24 clicks, Gaussian noise, 48 kHz, uniformly random 2.5–9.5 ms delays, copy amplitudes 0.15–0.5 and random polarity. Primary gate requires at least 80% of positives both accepted and correct within 0.15 ms, at most 5% of no-copy groups accepted.

## Regional and SAvEWhales comparison

Keep active transmissions, real whale audio and derived/synthetic signals separate. No score for unseen whale positions unless independent labels, geometry and synchronization are available. Seek a paired comparison on the same three receivers and events. Record any dependency on author access. No outreach, uploads or publication.
