# Check a tag record before using it

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S06](../../SOURCES.md#s06-depth-and-posture), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), [S19A](../../SOURCES.md#s19a-retagged-deployment) |
| For | People counting dives, aligning sound and movement, or estimating posture from tags. |
| They say | [“Biologging data are not always ready-to-use when you read them off the tag. Some corrections may be needed.”](https://animaltags.github.io/tagtools_r/articles/data-quality-error-correction.html) |
| You can now | You can now use these public examples to test a record checker against false dives, skipped seconds, reversed axes and slips. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | @sergey-nechaev ([pressure](../../experiments/pressure-faults/README.md), [posture](../../discoveries/drifting-posture.md)), @lazarevtill ([timing](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)), @abarsegov ([axes](../../discoveries/compass-repair.md)) |
| Made by | |
| Way | Program: [`tagtools` contribution via its listed bug-report channel](https://cran.r-project.org/package=tagtools); Archive: [Mendeley dataset note through versioning](https://data.mendeley.com/faq). |
| Date | 2027-02-28: [Bio-Logging workshop submission deadline](https://bls9sevilla.com/call-for-workshop-proposals/). |
| Offered | |
| Came of it | |

## What has to be made

Add `check_record()` in `R/check_record.R` after [`load_nc()`](https://github.com/animaltags/tagtools_r/blob/9b7bda5/R/load_nc.R) and before [`find_dives()`](https://github.com/animaltags/tagtools_r/blob/9b7bda5/R/find_dives.R). Take standard sensor lists and optional independent timing marks. Return intervals, reasons and checks that cannot run. Change nothing.

**Pressure first:** flag brief, implausible depth excursions: `sw15_078b` at 3,526 s, not `sw15_085a`. Check timestamp gaps or abrupt offsets against independent events: `sw15_091a` at 6,432 s, not `sw15_091b`. Compare magnetic dip spread under sign flips with [`check_AM()`](https://github.com/animaltags/tagtools_r/blob/9b7bda5/R/check_AM.R): `sw14_119b`, not `sw14_119a`. Check persistent orientation jumps across dives with [`prh_predictor1()`](https://github.com/animaltags/tagtools_r/blob/9b7bda5/R/prh_predictor1.R) and ascent speed: `sw15_061c`, not the apparent slide in `sw16_133a`.

## Small steps for others

- [ ] 5 min: Turn `078b`'s interval into a synthetic spike test in `tests/testthat/test-check_record.R`; keep a smooth real dive unflagged and assert unchanged inputs.
- [ ] 10 min: Port the interval test from [`faults.py`](../../experiments/pressure-faults/faults.py); take depth and speed limits from the caller, not from Dominica tag IDs.
- [ ] 15 min: Write a lesson, "find the faults": five short records, four with one planted fault and one clean, with a key. Whoever teaches with `tagtools` can use it as it is.
- [ ] 10 min: Write synthetic clock-gap, sign-flip and slip controls that assert a flag only when the corresponding evidence is present.

## What is not sure

Fast dives may resemble spikes. Without reference times, enough turns, or usable dives, return “not checked”, not “clean”. Dip alone cannot name the faulty sensor.
