# Plan: does every whale use the same click sounds?

@crimeacs with Claude Code, 24 December 2026. **Exploratory.** The recordings were already used to make our first six click letters. The rules under "Fixed before scoring" were written on the owner's computer before any result of the new recipe, and are public only with this pull request, so nobody else can confirm the order.

## Why

Our first recipe sorted the spectrum of single clicks into six groups. On the tag of Atwood (IDN 5586, sw061b) it gave dull letters to 84% of clicks on the way down and 14% on the way up. The dull calls were also the loudest. The recipe subtracted each click's own background and cut everything more than 48 dB above it.

## Fixed before scoring

- **New recipe.** Same seven time steps and 23 pitches, no upper limit, one background for each recording: the median of what comes 17 to 4.5 ms before its clicks. Clips cut from one tag deployment count as one recording where the deployment is known.
- **It replaces the old one only if it is no worse on three checks:** the same click on two hydrophones, loud clicks with water noise added at 30 and 20 dB, and letters inside one call against other calls of the same recording.
- Also reported: Atwood down against up, and sorting again from other random starts.
- **Movement.** Correct for depth, vertical speed, pitch, roll or shaking only if they predict both the brightness and the shape of Atwood's clicks on trips left out, with p below .05 when whole trips are shuffled.
- **Callers.** Shuffle calls between whales inside one day.

## Changed after seeing results

- Six letters became five: with the new recipe, six depend on the random start.
- Calls are named by click times. A first version gave a labelled clip's name to other calls in the same clip; it found a difference between whales (p .001) that is gone with correct names.
- The microphone and noise checks were run again with five letters for both recipes.

- Rhythm marks were added last, with the limits of our first alphabet unchanged. The five-use floor for a symbol was chosen without trying others.

- After review, 24 December 2026: added the quiet moments, the count of encounters and the one-step runs of the old recipe. The first version's answer, "shared", is withdrawn.

## Next test, fixed now

New calls of Scar (IDN 5727), named by the original researchers from a photograph or a tag, on at least three new dates, with at least three other whales of similar inter-pulse interval (within .2 ms) on the same dates. **Prediction:** at least 80% of Scar's clicks are letter I, and the other whales' share is at least 20 points lower. Fewer dates or no whale of similar size: no verdict.
