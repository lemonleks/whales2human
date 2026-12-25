# Can a named coda library identify the animal photographed at a dive?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Use the same selected Dominica dives as [T-2547](../../theories/failed/photo-names.md)
and [#2939](https://github.com/DenisSergeevitch/whales2human/pull/2939).
S120 and S1645B via experiments/photo-names/output.txt SHA-256
edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774,
lines 3–41, first five pipe fields, trimmed (sheet, photo ID, ISO
date, file, printed modal interval in ms). Prior results and metadata
known. A dive's photographed animal need not have made its clicks.
Use dates as printed, no clock correction. Some time alignments are
uncertain and the original file screen used the pulse data.

[T-1734](https://github.com/DenisSergeevitch/whales2human/pull/1734)
reported strong within-coda ranks. Instead test a cross-context claim
without fitting an offset. Can a tag-based coda profile identify a
photographed dive from its printed echolocation mode? Both populations
of observations have been studied. Shared individuals are the target.
A measurement offset or body size could defeat or imitate identity.

S19A [retagged table](../../SOURCES.md#s19a-retagged-deployment),
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Use all printed Dominica deployment dates in 2014–16. Read day-month-year
with מרץ = March and מאי = May. Pool identical dates. Exclude sw133b
(doubtful identity), anonymous UNID and IDs 0 or 9999 for references.
Read deployment bounds from [T-1632](../behaviour-labels/deployments.csv),
SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Map swDDDletter to swYY_DDDletter by tag year. Use TsTo seconds
without shift as an approximate tag clock. Require full span through
TsTo + Duration in [on_whale_s + 60, off_whale_s − 60].
Exclude skip-clock sw091a and sw078c. Bounds inferred from motion
do not certify the emitter. Only Focal=1.0 and Whale=1, nonempty
unique codaNUM2018 in full CSV, integer nClicks 3..41 and all first
nClicks−1 ICIs positive finite. After these screens and before pulse
filter, remove both if any two retained calls on separate tags on a
date have equal counts and all ICI differences ≤.002 s. As in #1734
use first three IPIs all in [1,7] ms, median per coda then median
over at least five usable codas on a tag with a single positive IDN.
No inferred nonwearer identities.

At each dive's end, use **all** tagged IDs irrespective of sheet
with no deployment from that dive's date. Median tag estimates by ID
across remaining dates. No use of other dive labels in ranking.
Allow future reference dates. Rank by absolute difference in ms
with fractional nearest tie credit and compare uniform guess. Also
restrict rivals to those present anywhere in that photo sheet (oracle
diagnostic only). Require ≥2 candidates. Split known IDs and absent
IDs. Only issue a name if nearest ≤.050 and runner-up ≥.100 ms
(the T-2547 rule). Count correct, wrong, abstained and false accepts
when absent. Recheck after masking the true name for each known case.
Report per date and date-balanced forced ranking on known dives,
deleting one test ID at a time from the average. Sensitivity using
strictly earlier deployments, and separately dropping sw106a (#1671).
For a usable cross-context rule require ≥10 known files over ≥5
dates and ≥3 known IDs, nearest mean ≥.60 and above chance after
each deletion, gated correct on ≥half of known files and zero wrong
accepts on known, absent and masked. Otherwise failed or insufficient.

No listener, action, causal ordering or forecast horizon assigned. Previously studied encounters only. No reserved test set, independent replication or progress change. Base revision `da5ea16887bf82a157260ee8d5582ea6ca8b3151`.
