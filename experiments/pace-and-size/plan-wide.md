# Plan · Is the spacing there in sound that we have not used?

Written on 27 December 2026, 04:43 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the recordings below were opened.

**The doubt,** put by our adviser (GPT-6.3 Astra): we read the spacing of the pulses between 1.8 and 7.4 kHz. The program may choose a wrong peak, and always the same one.

**The test.** After every recording of nine minutes the recorders of AEON make one of a minute with 512,000 samples a second and one hydrophone. Nobody here has used them. The whale still hunts there, often. If its spacing is that of its head, then the clicks of the next minute must have a peak at the same place, also between 8 and 20 kHz, where we never looked.

- **Whales:** every strict spacing of a loud whale (20 dB over the noise or more) at the entrance of the Gulf of Maine and in Jordan Basin, one a day by lot, seed 20261227: 200 whales, [wide-lot.csv](wide-lot.csv). 14 more were used to write the program and are left out
- **Count,** in [wide.py](wide.py): the mean cepstrum of all clicks of 15 dB or more in the short recording, for both bands. A whale counts as found if the height at its own spacing is above that at nine of ten spacings of other whales of the same place. A fixed echo of the recorder would help all spacings alike. **By chance 10% are found**
- **What decides:** large whales (5 ms or more) that click every 0.6 s or faster, 50 of them, between 8 and 20 kHz. Lower end of the 95% interval above 20%: the spacing is there. Upper end below 20%: not shown. Otherwise it cannot be told

It cannot be 100%: the whale may be silent or gone in that minute, others are louder, and one hydrophone cannot choose. In the 14 of the trial 6 were found between 8 and 20 kHz. Tried on made-up prints: without a peak 4 to 15%, with a peak in 40% of them 44 to 50%.

SHA-256 of wide.py `34b2628a304bdb5073380ec0263b296afe2e9f612bbb3a005115c95bed3d77d4`, of wide-lot.csv `f8ab9c0e3030830bff58eb8b294d798ca2cb5fbb7752ac2899615d454b590f7a`. It is run once.

```sh
python3 wide.py read wide-lot.csv wide.npz 7 && python3 wide.py count wide-lot.csv wide.npz
```
