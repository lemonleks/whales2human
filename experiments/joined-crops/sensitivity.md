# Can short joins or a lower threshold change the conclusion?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory addition after the primary scores and soft detector maxima.
The main test failed. The longest chain lasted 9.71527 s. More permissive
peak detection gave single-view counts as high as 14. Two questions
arise before interpreting these individual counts.

1. A real intersection in T-1583 is shorter than 50 ms. Repeat the
   identical join test with a minimum of 1 ms (rounded up in frames).
   Retain all 16 first-channel levels, check all pairs, every cycle and
   each assembled sample. Report additional edges, any placement
   conflict, groups and maximum duration. Do not pick a subset of
   edges if placements conflict. Check both physical span bounds and
   repeat the four main scores on this assembly if valid.
2. With the original 50 ms joins, use the soft detector for the
   full set of control rotations and the reversal. Apply the same
   two-count margin and the same two views. Determine whether any
   soft maximum exceeds every alternative's archive score. As a
   denominator, for each template count the number of components that
   could reach 12 at either threshold. Retain both the stricter
   threshold and the original primary decision. Do not choose a
   detector from this comparison. Check the number of detections in
   each winning component and report whether a winner is saturated
   at a digital limit. A limit sample need not be responsible for any
   particular peak.
