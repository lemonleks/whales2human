# Do quick replies add calls or bring them forward?

31 December 2026 · @SeiOkami with OpenAI Codex · Follow-up to [T-2815](../../theories/current/sparrow-control.md) ([#2815](https://github.com/DenisSergeevitch/whales2human/pull/2815)) · Frozen before scoring

In an identified pair of Java sparrows, let A finish a short call while B is between vocalizations. At that end, freeze an opportunity to count B's short call starts during the next 0.30 s and 5.00 s. Does a short-term surplus persist after roughly two ordinary solo gaps, or does the comparison catch up? The rival is that B's own serial timing and the pair's local activity explain the surplus or that the cue only advances calls already likely in that period. Compare real ends with two nearby sham ends whose B history and A's preceding activity look alike. A solo control overlays the exact same partner timing on the first bird's solo blocks, where that partner is absent. This is an observational benchmark of the timing inference, with no whale test or claim of causation.

## Source and clock

[S2815J](../../SOURCES.md#s2815j-java-sparrows-alone-and-face-to-face), Sota Kikuchi, Noriko Kondo and Hiroki Koda, [paper](https://doi.org/10.1371/journal.pone.0327024), [figshare v1](https://doi.org/10.6084/m9.figshare.29329889). The paper is CC BY 4.0. The data record gives no licence, so retain the original files privately and publish methods and aggregate derived results. No audio is needed. Verify these SHA-256 digests before reading.

| File | SHA-256 |
| --- | --- |
| labelled_vocalization_data.csv | e1eb57d11f3228fe4f7f8d478d9edd61e08d95f5fa4cb385f4e0c5c3200f9648 |
| experimental_conditions.csv | 1666c028d45c3227299cbeb5141b4d2f4e221e7dcfd19b26f5a34d30828cd649 |

Read UTF-8 with optional BOM. Join annotation 'part' to the stripped names in 'partname_pre', 'partname_exp' and 'partname_post' and their integer 'session'. Session metadata fixes the 900-second recording blocks. Use the middle block for the main comparison and its same-session first and last blocks for the solo control; use time in seconds from the start of each block. Identify individuals by 'id'. Only the exact 'type' value 'call' is a short call, including for earlier gap features. Other labeled vocalizations still count for the resting screen and activity counts. Use the middle-block sessions with exactly two labeled individuals each with at least 10 labeled short calls, as in #2815. Both directions qualify separately. Validate unique part names, finite times, 0 <= onset < offset <= 900, nonempty IDs, and that middle-block annotations carry phase F2F. An invalid block is flagged and excluded, with a count and reason. Collapse identical (id, type, onset, offset) rows within block and report duplicate counts. Time comparisons use exact decimal input and fixed decimal constants.

The authors used one microphone per cage and assigned callers by microphone level. Those attributions are independent of the reply timing checked here. No per-event path or assignment confidence is available from these two tables. Treat onset and end as times on the authors' recording clock, not measured receipt times. Require B quiet before and through the cue and apply the 10 ms timing check below. The outcome is a labeled start within the documented block. Missed, masked and miscredited calls remain possible. Count first and last candidate windows only where the full history and follow-up are inside their own recording block. Do not join blocks.

## Opportunities and matched comparison

Write A's recorded call interval as [u,t], duration d = t-u. Require 5.00 <= u and t <= 895.00. In the following tests, a labeled interval occupies its onset and runs up to but excludes its end. At the real opportunity require:

- The only A interval intersecting [u-0.30,t) is the cue. There is no other A call onset at t. B has no interval intersecting [u-0.010,t) and no interval starting at t. A or B vocalization during these screened intervals precludes the cue. The screen only uses labels with onset at or before t.
- B has at least three earlier short starts in this block. Define x = t minus its latest such start and g1 and g2 as its most recent and second-most recent complete short-call onset gaps. Use strictly earlier onsets for this history. Measure nA and nB as counts of all A and B vocalization starts, respectively, in [u-5.00,u). The cue is excluded from nA. Counts use only the applicable block.
- The two outcomes for B are counts of short starts in (t,t+0.30] and (t,t+5.00]. Record zero counts and ambiguous future overlaps as observed labels. Future starts, including additional A calls, never remove an opportunity. Separately report how frequently another A vocalization starts within those horizons.

For each real anchor use sham ends s = t + 0.05k, where integer k is from -600 through -100 or 100 through 600. A hypothetical cue starts at v = s-d. Require 5.00 <= v and s <= 895.00. At the sham end require no A vocalization intersecting [v-0.30,s) and no A onset at s. Apply the real B resting screen with v and s in place of u and t. Compute x, g1, g2 and nA/nB exactly as above using v and s instead. The maximum allowed history differences are:

- For x, g1 and g2 each, absolute difference <= max(0.10 s, 0.20 times its real value).
- For nA and nB each, absolute difference <= 1.

Among eligible sham ends on each side separately, minimize the sum of the five absolute differences divided by their respective tolerances, with ties resolved by smaller absolute shift then earlier s. The real opportunity needs one eligible sham on each side. Sham reuse is allowed and reported. For each horizon h the opportunity difference D_h is the real count minus the mean of its two sham counts. Each shams' observation horizon uses its own end and the same B, in the same block. The symmetric design keeps the windows near the cue in the same session and forces real and sham to have follow-up and similar immediately preceding activity. It cannot remove a shared state at finer timescales or guarantee that A did not anticipate a B onset.

For the impossible-exchange check, run the same procedure twice per eligible session using A's unaltered middle-block stream as a ghost and B's respective PRE or POST block as the sole outcome and B history stream. A must differ from the solo bird, and the solo block must contain exactly one annotated ID that equals B; unmatched directions and blocks are reported. Use the same time origin and bounds across blocks. Apply the same ghost interval and history screens; no hand selection of pairs, recordings or cue times.

## Score and sensitivity

Average D_h across anchors in a session and direction; then across supported directions of a session; then across sessions of a dyad; then equally across dyads. For solo, first average anchors within each phase and direction, supported phases within direction, and then apply the real aggregation. Denote the real averages E (0.30 s) and L (5.00 s) and the solo early average S. Report matched anchors, eligible anchors, short-call identities of the retained blocks, balance on the five matching variables, every session/dyad score and both outcomes including zeros. Keep private event locators, case weights and separate counts of cue, control and outcome exclusions. Repeat aggregation after omitting each one bird and all dyads that contain it; report all those ranges. Report dyad-omission ranges separately. Sessions keep both directions and all three blocks together; birds recur across sessions and dyads, so these are influence checks and descriptive results on the six birds. Rows, directions and sessions give no independent population sample here.

Require a primary support floor of 200 matched anchors, at least eight dyads and five distinct birds. Each bird-omission row must have at least 100 anchors, four dyads and four birds. Require the solo control to have at least 60 matched anchors, four dyads and three distinct focal B birds, with |S| < 0.025 calls/anchor. Report both solo horizons and phase breakdowns. This checks a false early surplus in the available control, with limited sensitivity in that cohort. A floor failure is unresolved, with the coverage and balance shown.

First require E >= 0.025 calls/anchor both overall and in every bird omission. If this fails, report **early excess unresolved** and give both absolute contrasts; a retained fraction has no stable interpretation. Otherwise classify the trajectory using the full score and all bird omissions:

- **Retained surplus** if L >= 0.025 calls/anchor and L >= 0.50 E.
- **Catch-up** if |L| < 0.025 calls/anchor and L < 0.50 E.
- **Unresolved trajectory** otherwise, including a larger late deficit or changes of classification across omissions.

Repeat the real calculation with every timestamp of A translated by -0.010 s or +0.010 s relative to B; rebuild eligibility, matches and outcomes. A retained-surplus or catch-up classification additionally requires both clock stresses to clear the same real support floors, early gate and classification, including omissions. Keep the clocks unscaled. A surviving fraction L/E may be shown descriptively only when the early gate clears. Neither a transient nor a persistent contrast counts as a listener-stage check on the translation bar. This 5 s comparison can indicate redistribution or persistence through its own horizon, with later compensation untested.

### What could this study detect?

The smallest registered early change is one extra start per 40 covered anchors, with a late retained surplus also requiring at least half the early excess. Prior published results give a 0.1–0.3 s response share of 14% over 4,123 calls, with 93% of those starts from four dyads. That shows an early contrast is plausible, alongside a serious omission risk. With 200 matches the minimum gross contrast corresponds to five starts if all anchors receive equal weight. These are repeated birds and moving-clock controls, so there is no justified power result from treating anchors as independent. Failure of support, falsification, early signal or robustness leaves the biological trajectory unresolved; no absent response is inferred. Before source scoring, verify with two synthetic checks. If the sham starts at +0.4 s and the real cue advances that same start to +0.2 s, D_0.30 is +1 and D_5 is 0. If a cue adds a +0.2 s start and the ordinary +0.4 s start remains, both differences are +1. A no-link synthetic check must yield zero when real and sham windows have equal counts. Artificial cases check arithmetic and eligibility only.

## Prior work and replay

The species and sessions were previously scored in [#2815](https://github.com/DenisSergeevitch/whales2human/pull/2815). We knew the paper's quick-response claim, the counts and dominance reported there, and the reused CSV parser and digests. No new event-level outcomes have been inspected for this plan. This is exploratory reuse of the same sixty sessions, with no reservations, new recordings or shared sperm whale encounters. [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) uses an early rate prediction and [#643](https://github.com/DenisSergeevitch/whales2human/pull/643) studies the first return after overlap. Here the late cumulative count distinguishes persistence from a transient advance on the same matched chances.

From the repository worktree, after the scorer is committed, run:

    python -I -B -X utf8 experiments/recheck-sparrow-reply-retiming/score.py --input-dir ../private

Expect the verified source pins, a coverage waterfall, the real and solo contrasts, omission/clock checks and a registered outcome. Independently rebuild both opportunity histories and decisive counts without importing the scorer.
