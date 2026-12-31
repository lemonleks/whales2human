# When the first clicks of two linked rows disagree

[T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049) ·
[Reconstruction and replay](../../experiments/click-transport/README.md) ·
[Related timing questions](shared-rhythm.md)

In the second exchange on 31 March 2015, two series share an entry
on the other tag. Splitting it into 15 and eight clicks admits two
row links. One supplies eight matched clicks. The other supplies
only the first pair by elapsed time, outside the 200 ms limit used
to establish the link. The 15 supporting clicks of that row link
are a different selection.

**Open question.** Which arrivals actually correspond across tags?
The original 226 identities can all be transported within 10 µs
on both recorders after the repair. Keeping the same rank would
recover only 13. The new nine include the suspect pair. Neither
version establishes physical identity. The [separate stress test](https://github.com/DenisSergeevitch/whales2human/pull/5051)
compares single deletions. A decisive check needs local waveform
correspondence and independently anchored clocks for the disputed
link, with allowance for competing paths and missed earlier arrivals.
