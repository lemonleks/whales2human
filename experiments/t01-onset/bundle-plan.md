# T01 · Does a waveform and two movement tracks give us a complete pair?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5529](https://github.com/DenisSergeevitch/whales2human/pull/5529)
[Scoring rules](plan.md) · [Earlier search](both.md)

Exploratory access and timing audit. The original four decisions, the
May failures, catalogue dates, other teams' inferred WhAM placements,
the 061b/c offset and archive descriptions are known. Before the new
WhAM motion screen we also know that versions 1 and 2 of S06 have the
same file digests and that the two Japanese downloads with overlapping
timestamps lack sound and pitch. No fresh holdout or change in endpoint.

## Complete records

Require two distinct sperm whales with overlapping on-animal intervals,
waveforms from each, depth and body pitch through both histories and
the required follow-up, and a documented mapping between the streams
with timing checks. Require the original direction and prefix checks.
Do not promote stereo channels, common file dates, pressure at clicks,
a modelled trajectory, or substituted readings from another deployment.
A new qualifying encounter would still need the [original](plan.md)
movement and support screens. Replay S01 and S19A separately. Withhold
the full-data score if the inputs or comparison dates fail.

Compare the two S06 catalogue inventories by name and SHA-256. Verify
MATs against [pins](../inputs.sha256), inspect variables and sampling
rates, enumerate all unordered same-day pairs and count S01/S19A
cross-tag links from [#3074](../../tools/coda-pairs.md) on each.
Check other field releases for clock overlap, attachment and channels.
Distinguish unavailable data from an observed absence.

## One-sided check on a different date

On 2 March 2015, [#914](../../theories/current/stereo-caller-label.md)
assigns 218 S07 stereo excerpts to a single recorder, 061b. S06 holds
motion on both 061b and 061c. The [companion clock](../companion-stop/companion_stop.py)
adds 3833.84 s to 061c. Could the recorded prefixes even land on usable
motion on both sides? Expect some paired histories, but no independently
verified 061c audio. Count any actual two-sided recovery separately.
Do not equate time projection to sound arriving on 061c.

- Verify [218 pins](../coda-in-progress/inputs.tsv) for 1204–1422,
  excluding the one-second 1390 from matching as in #914. Sort S19A
  lines 2–219 by REC in first appearance order, then numeric Whale,
  then line. Require 061b, two channels, 120 kHz, PCM16 and length
  Duration plus 1 s within two samples. Require at least five clicks
  and first four gaps ≥15 ms. Use decimal sums and the strict 0.500 s
  cutoff. This is a feasibility ceiling. Allow all roles and overlaps.
- Check for five pulses following [the turn test](../turn_clips.py).
  Apply a third-order Butterworth bandpass 2–30 kHz in SciPy SOS, both
  directions, default padding. Sum squares across channels and take a
  centred 24-sample uniform filter with SciPy defaults. First sample
  target 60000. Add cumulative delays rounded to samples. At each
  target take the earliest maximum within ±240 samples inclusive.
  All five must reach 100 times the whole-file median power (positive
  median) and the span of their offsets must be ≤120 samples. Repeat
  reversing the four rounded gaps and rotating them left one place.
  Retain only hits missing in both controls. Retain the published times
  for grid placement. These checks cannot identify the caller.
- Project from the 061b first and fifth marks to 061c by subtracting
  3833.84 s before flooring onto the 10 Hz grid. Count continuous
  coverage of both tags under the original rules (wear, pressure,
  pitch, 180 s on the hypothetical recipient) separately from the
  shallow, speed and pitch vetoes. Check both potential directions,
  ignoring caller labels. Repeat with each integer shift of 061c
  from −10 through +10 ticks. Report the centre, any and all shifts,
  counting each row once per direction. No inference of valid clocks.
  Do not inspect projected outcomes or infer a response.
- Search the 061c S429C list at the projected times for a candidate
  counterpart. Permit any first hit within ±1 s, require detections
  within ±5 ms of each subsequent delay relative to that hit, and
  repeat with the centre moved by ±10 s. Insert each template on an
  otherwise empty list as a code check. The earlier failed positive
  control on [five dates](recovery.md) rules out treating gaps as
  silence. Even a match here cannot replace the missing waveform.
