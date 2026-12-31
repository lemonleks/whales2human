# Can peak timing separate two collisions?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc after the rank screens.** I know clips 1259 and 1263 admit
rows from incompatible dates (S28V FULL 7170/8989, 7174/9908).
I know the date and gaps. This check was written before calculating
their peak errors. Use all 147 known calibration rows from plan.md.
For each row compare against *every* other eligible S28V FULL row
under tail.md matching native duration within two frames, with
the same click count and different date. No stretching or fitted
offset. Retain the same S07 order mapping and 0.5 s boundary. Use
the reference S19A intervals. Include only the first channel in
the primary comparison. Show channel two, all links and individual
collisions separately. No independent encounter.

Filter after resampling as in plan.md. At each interior reference or
competing cue select the center with maximum energy from −8 through
+8 ms at one-sample steps. Use sums of squared samples from −6
through +6 samples inclusive at 48 kHz. Break equalities toward
the earliest. Record median absolute cue error across the interior
clicks. Smaller is better. Compare reference versus each alternative
separately, counting ties. Repeat with ±4 and ±12 ms search
half-widths. Report a robust separation for one case only if the
reference has strictly lower median error on both channels at all
three widths. This uses a peak and estimates positioning of a cue.
Peak selection can reflect a stronger echo or neighbour. This cannot
identify a direct path or establish an actual recording date.
