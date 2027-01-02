# Can we flag a bad relative start without trusting either start time?

1 January 2027 · @maximlafe with OpenAI Codex · exploratory audit for
[#5533](https://github.com/DenisSergeevitch/whales2human/pull/5533)

[T-4543](../hour-early/README.md) already reports the hour on 078a and
090b. [T-3643](../click-source-clocks/method.md) used regular click
trains to check coda timing. Here search all pairs with no starting-time
prior, withhold regular trains from the coda estimate and check false
matches across days. These are reused encounters. I have seen tag names,
listed starts, earlier reports including the 091a skip, and the 090a/b
estimate. No behavioral test, new encounters or independent replication.
The target is a coarse offset warning before checking coverage.

## Frozen calculation

* Use all unordered pairs of the 23 S19A tags. Keys are year from Date
  and day-of-year plus suffix from Tag. Sort by key. In both catalogues
  delta = local A minus local B at the same arrival. Add delta to B to
  express its seconds on A. Compare to listed start B minus start A
  only after matching. Missing start gives no clock verdict.
* From S19A TsTo and consecutive positive ICIs make the first five
  clicks (four if only four, skip shorter calls). Require equal prefix
  lengths. From S429C unique sorted sss take sliding eight-click runs
  with every gap 0.25 to 1.5 s inclusive, following T-3643. Use sw16_134ad
  for Dominica 134a. For S429C mask every S19A coda from 60 s before
  its first click to 60 s after its last, including short calls.
  For both catalogues on 078c stop before 16346 s. On 091a convert
  S19A to continuous seconds by adding 11.23 s from 6432 onward,
  dropping calls straddling the cut. In S429C use its own continuous
  times and omit runs meeting [6432,6443.23]. Report how the uncorrected
  091a coda offsets cluster separately as a diagnostic.
* Treat sequences as candidate copies if the range of their paired
  click differences is at most 4 ms (round absolute times to nearest
  microsecond first). Take the median difference. Retain only mutual
  unique matches within a pair. In ascending A then B time greedily
  discard any match reusing or overlapping an accepted sequence on
  either recorder. Match the two catalogues separately.
* Densest closed 1 s band of differences wins, ties to lower edge.
  Report count, span of first-click times on A, median delta, median
  absolute deviation and largest residual from that median. Compare to
  strongest band after removing matches within 1 s of the median.
  Require at least 3 matches, span at least 30 s, and strictly more
  than twice the runner-up count for each catalogue. A rival with
  3 matches spanning 30 s also blocks a single-offset verdict.
* Require both estimates within 1 s of each other and overlapping
  first-to-last support on A. Report the coda median as the estimate.
  Compare to the listed difference with a 2 s tolerance including
  rounding and path variation. Within 2 s of plus or minus 3600 s
  report a likely hour error, otherwise flag a discrepancy if over 2 s.
  Require review even on agreement. No inferred drift or automatic
  correction. Different path lengths can change apparent lag.
* Fail the screen if any cross-date pair passes both channels, or
  if 090a/b gets a confident wrong verdict. Report abstentions including
  missing streams, local-only support and all no-match dates. Contrast
  against using the log as given. Test synthetic offset, clock jump,
  repeated trains and wrong-date controls. No train is an independent
  whale or trial. A common error in both starts is invisible.

Implementation note before matching · 1 January. One 54-click row
exceeds the 40 ICI fields. For every exclusion mask take the larger of
listed Duration and the sum of available within-call intervals. Reject
nonpositive intervals in a matched prefix. Shared endpoints count as
overlap. The raw 091a diagnostic changes only offsets, using the same
non-straddling coda rows. The comparison is by distinct time spans,
not independent animals. No verification outside the matched spans.
