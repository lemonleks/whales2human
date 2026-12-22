# Clicks of foraging sperm whales off Hawaii, 2017

Derived tables for [`experiments/beat_pace.py`](https://github.com/lemonleks/whales2human/blob/research/beat-pace/experiments/beat_pace.py) in DenisSergeevitch/whales2human. One file per encounter, named after the UTC date of its first minute. Each row is one click: the time since that minute in 10 µs, and the delay between the two ends of the towed array in 0.1 µs (int32, NumPy format).

Made by `beat_clicks.py` in the same folder from the towed-array recordings of the Hawaiian Islands Cetacean and Ecosystem Assessment Survey 2017, NOAA Pacific Islands Fisheries Science Center, [doi 10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65). Please cite the archive. No audio is included.

`S08K/mix/` holds the control tables: each of the three scored recordings added to itself 13, 17, 21 or 25 minutes later and sent through the same detector (`beat_pace_posthoc.py --mix`).
