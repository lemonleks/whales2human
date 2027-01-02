# Which two tags recorded together?

T01 · @maximlafe with OpenAI Codex · 1 January 2027 · [Plan](plan.md)

**Start with the archive's deployment keys for Figure 9A.** A device
number can refer to several deployments. If a date search helps, include
the 17:33 row alongside 19:17 and 20:10 UTC on 2 March 2024. The earlier
tag could still be active even if the last two never recorded together.
This is a lookup suggestion for the [existing inquiry](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8282780386).
No new contact, field access or reservation.

## What the public tables settle

* [Vogt et al., S2](https://doi.org/10.1371/journal.pone.0328037.s004)
  ([credit](../../SOURCES.md#s1062d-drone-attempts)) gives 11 attachments
  in 20 attempts. Four on 2 March give six same-day combinations.
  Two on 28 February give one, lost if we exclude the starred early
  detachment. The other five attachments are on separate dates.
  This reproduces the [earlier count](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8122272881).
  The screen excludes cross-midnight pairs and deployments absent from S2.
* The [seven gaps](gaps.txt) keep their order if the listed time is take-off
  and we add each flight duration. The smallest changes from 53 minutes
  to 52 min 57 s. Seconds are illustrative given minute-resolution stamps.
  Neither calculation measures overlap.
* The [drone paper, Fig. 7 and text](https://doi.org/10.1371/journal.pone.0328037.g007)
  describes one March deployment lasting three hours, with roughly 40 + 20
  seconds to attachment. Of five March successes, only 17:33 on 2 March
  lists exactly 60 seconds. Allow six seconds either way and 14:32 fits too.
  Allow 30 and all five fit. This post hoc clue cannot identify the row.
  **If** the 17:33 attachment lasted three hours it would reach 20:33,
  76 and 23 minutes past the next two listed times. Those are margins
  on one hypothetical attachment. The other tags could detach immediately
  or lack usable motion. No March row is assigned to a named whale.
* [Vogt et al., Table 1 and §8](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0337093#sec044)
  ([S147C](../../SOURCES.md#s147c-logger)) lists ten deployments with audio,
  seven with behavioral and environmental data. Manually check the three
  rows for device 7. Two have both kinds of data and one lacks the latter.
  Device 6 is the example in panel **B**. Table 1 lacks dates and S2 lacks
  deployment keys. Both pole and drone methods were used. The picture in
  [panel A](https://doi.org/10.1371/journal.pone.0337093.g009) shows
  two tagged animals. These sources leave their common usable time unresolved.

## Optional offline check by the holder

Use the [synthetic example](example.csv) as the exact CSV layout. No audio,
outcomes, coordinates or actual IDs. Keep all files and results local
unless the holder approves an aggregate. Python 3.10+ standard library.

* Assign opaque keys using letters, digits, hyphens or underscores. Use
  one group per encounter, one deployment per attachment and consistent
  physical device and wearer keys within each group. Resolve aliases,
  conflicting device assignments and duplicate coverage across groups
  first. Use ? for unknown device, wearer or error. Never assign different
  tokens to an uncertain pair to make it pass.
* For each deployment supply continuous verified runs of attachment,
  usable audio and usable motion (including required depth and orientation).
  Split at gaps and join uninterrupted file fragments before export.
  Use integer milliseconds relative to one shared origin per group,
  inclusive start and exclusive end. Correct offsets and drift first.
  Round bounds inward and error upward. Supply a worst-case residual
  timing error over each run, including any clock and boundary uncertainty.
* **Check the clocks independently of the overlap.** Compare distinctive
  sounds recorded by both tags near the start and end of each run, allowing
  for differences in sound travel time. Check again after a restart. One
  shared sound can expose a large offset but cannot bound drift. If the
  remaining error cannot be bounded, put `?` in `error_ms` for the affected
  runs. Zero means the supplied boundaries already account for all error.
* The script removes that margin from both ends before merging runs,
  intersects all three streams, then intersects distinct devices on
  distinct wearers. Unresolved rows and runs consumed by the margin
  are counted separately. Incomplete deployments lack a retained stream.
  A zero means insufficient demonstrated overlap. Check source metadata
  before interpreting it. Conservative trimming can lose valid time.

On 31 March 2015 off Dominica, the listed start of 090b was an hour
early relative to 090a ([T-4543](../hour-early/README.md)). Assuming
uninterrupted audio and motion during estimated wear, [@sergey-nechaev's
review](https://github.com/DenisSergeevitch/whales2human/pull/5533#pullrequestreview-6584582204)
found **8.4 hours** of apparent overlap before the correction and **9.0
hours** after it. Neither duration verifies the alignment. This example
concerns the 2015 tags, separate from the 2024 flights.

~~~sh
cd experiments/tag-coverage
python3 -I coverage.py example.csv
python3 -I check.py
~~~

Replace example.csv with the private file for local use. In the example,
A and B share 5,800 + 4,800 ms, A and C share 6,000 ms and B and C share
2,900 + 1,900 ms. Summing pairs yields 21,400 ms. The union covers 11,800 ms
once. The longest uninterrupted run on one fixed pair is **6,000 ms**.
The [independent calculation](check.py) enumerates individual milliseconds
in 1,000 seeded synthetic groups and checks all three measures.
It also tests two successive one-hour deployments. Copying the first
start time to the second creates an apparent hour together. Marking the
second clock unknown withholds the pair until its timing can be checked.

A group count says nothing about independent dates. A common interval
still needs verified sources, direct arrivals, adequate baseline and
follow-up, and a check for reused recordings. Continue with the
[blinded inventory](../../theories/current/paired-data.md#blinded-inventory).
No listener prediction was tested.

## Replay the public count

With PyMuPDF installed, save the S2 PDF outside the repository. The script
checks the SHA-256, extracts the table and prints [expected results](gaps.txt).
The logger comparison above is a separate manual reading.

~~~sh
curl -fLsS 'https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0328037.s004' -o /tmp/vogt-s2.pdf
python3 -I flights.py /tmp/vogt-s2.pdf
~~~
