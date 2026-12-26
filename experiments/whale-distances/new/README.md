# 5,113 more whales, and 13 dates on which nobody had one before

For the [count of whales per area](../../whales-per-area/README.md) we heard 32,060 more recordings than for [distances.csv](../distances.csv), which stays as it is. Here is what was in them.

| File | What |
| --- | --- |
| `distances-new.csv` | 5,113 whales in 3,594 recordings, the columns of `distances.csv`. Whales without a distance stay in, `why` says the reason. A blank `high` means that there is **no upper limit**. New: `source`, `known_date` |
| `recordings-new.csv.gz` | Every new recording, also those without a whale: from when to when it was heard (UTC), `seconds`, `noise` in dB, number of `whales`. `can_tell` is `no` on nine days of `AE22023-705` with mechanical pulses: there nobody can say whether a whale was near. `drawn` and `undrawn_too`: so many were drawn by lot from so many of the same six hours |
| `new-dates.csv` | 13 dates and 14 whales, 85 km inside and in Jordan Basin: the lot has a whale, and it is none of the `known-dates.csv` of @abarsegov (178 dates 85 km inside, 156 in Jordan Basin, from his [`ad60c09715`](https://github.com/abarsegov/whales2human/tree/ad60c0971556520aa50c9e60b249fbea65e02830/experiments/gulf-course-new-dates)) |
| `tracks-new.csv.gz` | The bearing of each of these whales every half minute, degrees from north |

**Where a recording comes from** decides what it is good for. `drawn by lot`: one of the recordings of six hours that nobody had heard, two at the entrance and four 85 km inside from December to May. `20 to 60 minutes beside a known whale`: on known dates. `heard before for its clicks or for a ship`: at the entrance, distances are new, the whales are not.

**The 13 dates are no fair sample of dates.** One recording in six hours finds a date with whales in many recordings far more easily than one with a single whale. Whoever listens to all recordings of these dates learns something about whales that stay, not about all.

`python3 new_table.py TRACKS` makes the four files from the tables of the count.
