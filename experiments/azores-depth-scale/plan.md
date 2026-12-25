# Tag depth against echo delay: rules

**Exploratory.** Written locally on 24 December 2026 before any delay was compared with a depth, not published beforehand. We had read the field names and [T-2349](../../theories/current/coherent-surface-alias.md), which uses the same marks. What came after seeing outcomes is named below.

**Data:** [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure), tag sw17_196a, one sperm whale, 27 dives, files from [Zenodo 3981161](https://zenodo.org/records/3981161) with the MD5 sums in [check.py](check.py). Marked `surface` and `bottom` tracks, 25 Hz `depth_data` with its own `dive_start`. All of it was used before in this repository.

1. **Surface.** The tag is on the whale, so the echo goes up and comes back: delay x speed / 2 = mean of the depth at the click and at the arrival. Speed 1,500 m/s fixed in advance, no fit. Marks shallower than 20 m left out.
2. **One scale** taken from other dives, scored on the dive left out (planned as odd against even dives; changed to one dive out because only five dives have marks).
3. **Control:** the depth 60 s earlier or later.
4. **Seabed.** Median delay of one marked track predicts the next track that starts 10 to 600 s later: the delay shrinks by 2 x depth change / speed. Against "the delay stays the same". Pairs with a median depth change of 20 m or more. Added after seeing the surface result: the scale that fits best (.8 to 1.4 in steps of .002), also on dives without surface marks.
5. **Range:** 95%, dives drawn again.

**What would count against a scale error:** a ratio that changes with depth or from dive to dive, or seabed echoes that fit the tag's depth as it is.
