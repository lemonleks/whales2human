# Implementation conventions

30 December 2026, after the [plan](plan.md), before counting slots or
scoring any scenario. No threshold change.

A gap of zero counts as touching, as in the non-overlap rule of #2649.
The synthetic window includes both endpoints [0, 2000] ms. A predicted
time is not evidence that B had time to hear A. The marker is available
before the decision. There is one synthetic opportunity per independent
trial. Count ties even if every trial abstains. Use the same draws for the
two causal constructions. Every hypothetical marker miss is independent
of the other inputs. For q = 0 or 1 enumerate only positive-mass cases.

For a tag with no four-call run, count zero starts. Resolve a zero tie
by the same lexical rule. Use one prefix per run. A missing or changed
Bout on the sixth mark counts as missing. After dropping the busiest
date subtract its completed slots and count the remaining represented
dates. If every date is empty use zero trials.
