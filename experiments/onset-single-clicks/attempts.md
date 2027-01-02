# Attempts

Version 2. The thresholds in `plan.md` were not changed. There is no version 3 in this pull request. The attempts of version 1 are in `first/attempts.md`.

## 1 January 2027, the check in `check.txt`

`check` finished. `pipeline pass=no`. Five of the six requirements failed. One passed.

The frame check passed on `2022`, `2023` and `2024` (427, 342 and 306 rows, each mean 1.0000). Screens C1 and C2 would have removed no published row on any of the three (`published_rows_screened` count 0, and the rows were kept).

One transform was fitted on the committed rows of each deployment, with no listener in the fit.

- `2022`: 379 pairs, a rotation by −23.2000°. The differences have largest gap 355.4°. The sums have largest gap 16.1°. 489 of 591 published cases have a beginning within 2 s. 478 cases are recovered.
- `2023`: 280 pairs, a reflection about 64.9000°. The differences have largest gap 20.7°, so they are not a rotation. The sums have largest gap 354.5°. 451 of 559 published cases have a beginning within 2 s. 404 cases are recovered.
- `2024`: 251 pairs, a reflection about −129.3000°. The differences have largest gap 23.3°. The sums have largest gap 349.6°. 392 of 456 published cases have a beginning within 2 s. 355 cases are recovered.

The pools are 833 of 1,047 (floor 943) and 404 of 559 (floor 476). Both miss.

H2, on every case this pipeline builds on these three deployments and not only on the recovered ones, is −0.7053 points on `2022` with `2024` (band −1.16 to −0.16; 1,035 cases, 450 beginnings, 53 weeks) and −1.3859 points on `2023` (band −1.35 to −0.35; 565 cases, 207 beginnings, 25 weeks). The first is inside its band. The second is outside it. F p is 0.141400 and 0.049550. The bands are 0.1529 to 0.2529 and 0.1327 to 0.2327. Both miss. No onset was dropped. Bearings are not an input of H2. The bands were not widened and the floors were not lowered.

Recording screens remove one published case on `2022` and one on `2023`. Length mismatches are zero. That loss is too small to explain the miss on recovery.

The count that follows is from this unchecked pipeline. Rule 1 gives no reading on either set.
