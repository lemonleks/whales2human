# One more challenge after seeing the shared block

All six flagged trio cases touch a single 199c block of about 228
minutes. A long excluded interval can remove a clustered excess by
construction. Is the observed location special among equally long
windows? Retain only that 199c block as a mask. Slide its exact
duration over every 199c minute start with continuous 199c coverage
through the block. Do not wrap. Keep real A and B coverage and
movement links fixed. Exclude either forecast interval [t,t+15 s]
touching the block, rematch and report counts by size and excess
bounds. Compare with the observed mask and all nonidentical positions
leaving the same number of pairs. Count how many also allow zero and
force zero. Verify by complementary permitted starts for each edge.
This checks time clustering, without exchangeability or a p-value.
