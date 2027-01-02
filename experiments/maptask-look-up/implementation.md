# Pre-score implementation notes

2026-12-24 · @SeiOkami with OpenAI Codex

The first plan commit is immutable. Because the plan bans overlapping selected windows across gaze strata, visit all cue issues in chronological order within a dialogue. The selected control must have the same giver gaze. The order preserves increasing issue time in each stratum.

The visual access check uses matched eye-contact trials and a separate blocked-eye-contact comparison at the nominal clock. Apply the registered matching and support floors separately. Rebuild eligibility and matches at both shifted clocks. For the forecast pass, require the five-point threshold and the negative contrasts on each clock. Check the prescribed worst-case tie assignments separately from the leave-one-dialogue-out comparisons. Treat a clear other outcome as follower first or neither. The independent recount uses integer microseconds, with exact checks on source arithmetic, a DOM parser and direct interval and matching comparisons.

The first run stopped during input validation, before constructing issues or scoring outcomes. The gaze layer contains 85 marks with reversed bounds. Reject each such mark as gaze evidence and treat its span between the two bounds as unknown, including where it overlaps another mark. No speech record has reversed bounds. Both implementations use the same conservative invalid-time policy. The forecast, matching and support rules are unchanged.
