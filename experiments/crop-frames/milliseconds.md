# A millisecond calculation recovers the positions without using length

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Follow-up after the length rule was found on this same day.**
The 23 one-frame misses in the [original check](README.md) can
be reproduced without reading a single sample or even the length.
On the original sw061b rows, Python binary64 gives all 71 observed
relative placements and all 218 observed lengths with these operations.

```python
from math import floor

t, d = float(row["TsTo"]), float(row["Duration"])
a = floor(((t - 0.5) * 1000) * 120)
b = floor((((t + d) + 0.5) * 1000) * 120)
frames = b - a
```

Here `a` is a candidate position and `b` an exclusive end.
For a displacement use the difference of two starts. **Only TsTo
enters the start calculation.** Duration enters the length check.
The [implementation](milliseconds.py) provides `begin(t)` and
`end(t, duration)`. Keep the multiplication order. Converting to
milliseconds and then multiplying by 120 frames per millisecond
rounds twice. Some nominally integral starts land just below the
integer, so taking the floor moves them back a frame.

For example, [pydub 0.25.1](https://github.com/jiaaro/pydub/blob/v0.25.1/pydub/audio_segment.py#L300-L319)
uses [integer conversion](https://github.com/jiaaro/pydub/blob/v0.25.1/pydub/audio_segment.py#L445-L450)
after [scaling milliseconds](https://github.com/jiaaro/pydub/blob/v0.25.1/pydub/audio_segment.py#L991-L997)
for positive interior positions. This illustrates plausible arithmetic.
The extraction program and uncut source origins remain unknown.

## How many ways did we try?

The follow-up compared **585 candidates after inspecting the data**.
It adds to the earlier [rounding checks](edges.txt). Several paths
are equivalent on this material. There were 210 distinct arrays of
starts and lengths and 198 distinct arrays of pair differences and
lengths. Two paths fit both outcomes exactly. The best remaining
joint fit was 59/71 and 202/218. See the [counts](milliseconds.txt).
These are finite reconstruction scores on one reused date. They
supply neither a significance level nor a prediction on a new recorder.

- 32 paths convert seconds into 1, 1,000, 10,000 or 1,000,000 units
  per second using exact decimal scaling before conversion or binary64
  arithmetic throughout. Convert back by multiplying by the rate per
  unit, dividing by units per frame, dividing by scale first, or
  multiplying by rate first.
- 30 paths split seconds at whole blocks of 1, 60, 600, 3,600 or
  86,400 seconds and scale the remainder. Use decimal, binary64 or
  a binary32 remainder, restoring the integer block in frames before
  or after quantizing.
- Three paths round seconds to binary32, frames to binary32 or both.
  Apply floor, ceiling or nearest with even ties to both endpoints
  of each of the 65 paths. Test end minus start with −1, 0 or +1
  extra frame. The same operation applies to every file.

## Limits of equivalence

The other successful path uses `floor(x * 1000 * 120000 / 1000)`
at each endpoint, where `x` is the same binary64 time in seconds.
The paths differ numerically at 45 of the 436 endpoints before
flooring and at zero afterwards. [Exact rational emulation](verify_ms.py)
of binary64 rounding agrees with both calculations. A **synthetic**
TsTo of 0.5343 seconds separates the paths. The start becomes 4,116
or 4,115 frames. See [verification](verify_ms.txt).

Both paths move 35 starts back one frame. Both agree with the length
rule on all 137 clips with shared audio. They differ from that rule
on two of the 81 isolated clips, where this test cannot choose.
Translating every start by one frame still gives 71 matches.
This method specifies a consistent placement within each connected
component. It cannot link disconnected groups on an absolute clock.

Additional checks after the search show how fragile the arithmetic is.
Multiplying by 120,000 directly gives 48/71 and 181/218. Moving all
parsed TsTo values to the preceding representable binary64 numbers
gives 39/71 and 73/218. Moving to the next gives 48/71 and 180/218.
Changing Duration the same way leaves both scores perfect. Moving the
half-second padding after the conversion to milliseconds also leaves
both perfect. There may be further equivalent mechanisms.

## Replay

Use the [same inputs](README.md#replay) from this directory.
The first script also checks the starts against PCM. The second reads
only the original CSV and verifies floating-point arithmetic.

```sh
python3 -IB milliseconds.py "$TABLE" "$WAV" ../stereo-caller-label.sha256
python3 -IB verify_ms.py "$TABLE"
```
