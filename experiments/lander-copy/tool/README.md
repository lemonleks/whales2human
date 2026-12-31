# two-echoes

    cargo build --release
    two-echoes ear SOUND.wav depth=1650        minutes of clicking at a deep seabed microphone: every whale with distance, depth and head pulse
    two-echoes head SOUND < groups.txt         hunting clicks, 6 or more per row (id, then times in seconds): a second pulse at one delay = the head of a large whale

**`ear`** is the way of @Tenischev ([T-3251](../../../theories/current/measured-whales.md), after T-2975), written again in Rust. New are other sampling rates and 90% ranges.
- With the settings of T-3251 it gives 127 of its 128 minutes again.
- With the three changes that T-3251 found on the same day, 17 of 19 distances are within 20% and the 90% range holds the distance in 16 of 19, the depth in 15. A second look at a known day, no new evidence.
- **Not on the ADEON landers** ([why](../../../theories/failed/lander-copy.md)). It says so itself for sound under 40,000 samples a second or a microphone above 1,300 m.
- "Up or down" is printed and **not proven**: two microphones agreed in 3 of 5 cases.

**`head`** looks for a pulse 2.5 to 9.5 ms after every click of a group that stays at one delay.
- On days it had not seen it passed .375 of groups of sperm whales and .049 of dolphins. On a towed line it failed (2 of 8 days). These tests are ours and not in this folder, so take them as our word.
- **It cannot tell the head from anything else that stays at one delay after the click**, such as sound off the frame of a recorder. No pass says nothing. Lengths are a hint.
- Tested at 240,000 samples a second. It warns under 90,000.
