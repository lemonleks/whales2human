# Follow-up before trying a duplicate veto on other days

31 December 2026 · @Serouce with OpenAI Codex

The original [plan](plan.md) and
[first results](https://github.com/Serouce/whales2human/tree/ca1e0f32c88fbf96e610ca2be105becfbcfbaf90/experiments/second-look)
stand. After scoring, we measured the nearest neighbours of each
extra mark on untouched Savannah audio. Of 8,069 additions, 2,581
were within 20 ms of an ordinary mark and 3,659 within 150 ms of
one within 6°. These are risk indicators, not verified duplicates.
Do not choose a method by rescoring those same files.

## Freeze one stricter candidate

Apply the entire first plan including the two earlier beats.
Reject a guarded addition if any ordinary mark **or any other
guarded addition** lies within 320 samples, or within 2400 and
6° of it. Use both sides before removing any marks. Remove both
in a close pair of additions. Never remove an ordinary mark.
Compare ordinary, first guarded and strict. The 20 ms radius is the
site isolation criterion and 150 ms the history exclusion.
A reflection further away or from another direction can still pass.
A nearby genuine arrival may be lost.

Use [#5142](../neither-day/plan.md) E and F [cuts](../neither-day/views.csv)
with [verified audio](../neither-day/audio.csv), excluding every UTC
date in [the Savannah test](files.csv). Retain the lexically first
view per remaining date so one long day cannot dominate. These are
different dates and recordings from #5229, though the site and
instruments are familiar. These outcomes for the new fits have not
been examined. The recordings have seen other analyses including
wrong-day pairing, and activity was selected by the old detector.

* AMAR384 E. Before Oct 2019, start hour 01–22 UTC, ≥500 s, fit ≥70,
  whales ≥1, maximum catalogue clicks per day, earliest on ties.
  Subtract 51 s from the file stamp for the date. Keep 50 of 63
  dates (Nov 2018–Sep 2019).
* AMAR705 F. 2020 except start hour 23, ≥500 s, fit ≥70, whales ≥2.
  Of 181 files on 34 dates, 160 on 29 dates remain before taking
  the first per date (Jan–Oct 2020).
* Same [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
  credit, access terms, preprocessing and scope as in the first plan,
  first 180 s, no partial dates, stop on missing inputs. No identity
  or independence of animals assumed. All dates remain separate
  from the first experiment. No biological claim.

Repeat the exact same site selection, interventions, direction and
time scores, bootstrap and thresholds from the first plan for
**strict versus ordinary**. Require a positive net gain on both
384 and 705. Also require fewer new marks than the first guarded
version on each instrument on untouched sound. Report cost against
that version. Add a third constructed negative subject to the
same 0.5 point tolerance. On the split background add the very
same scaled channel 1 pulse (as used for Pulse, same original
four-channel gain) to all channels with zero delay. This models a
common electrical transient, incompatible with a single far-field
arrival on a tetrahedron. The split background can perturb the fit.
Count any mark in ±64 as for Split and Stagger. All other decisions,
including what fails and exposure limits, unchanged.
