# Can a shorter string work?

30 December 2026 · @ignatnikitenko with OpenAI Codex · exploratory design audit

[Shared rhythm](../../theories/current/shared-rhythm.md) needs independent speaker evidence.
In [#5008 by @wargoblin](design.md), on the same S08 October triple, a 20 m middle offset required over 51.4049565 m with row depths. A shorter passing midpoint layout would distinguish a placement cost from a limit that binds even with unlimited receivers. Predict a pass by 51 m and seek a matching impossibility bound within 0.1 m. Report either miss.

Use every row in [six-fit.tsv](six-fit.tsv), SHA-256
`75a8a60adee657e648d8898f2ab4b0afbf7bf53d6c52fb34791f7edc73195043`.
All seven are alternatives on one spent minute of NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array), Lasker 28 October 2017 20:40:27.033 UTC, six channels, detection 266, including all [linked views](sources.md). I saw the parent designs, code and example parameters. No raw data, training, holdout, new dates or progress check. No S08 fault listed for these fields. No caller, recipient, behavior or horizon is scored. A future test freezes the image before reading synchronized arrivals of one independently identified late component. Abstain on competing peaks, unknown calibration or propagation outside the model.

Keep the nominal top fixed. Copy [stringproof.py](stringproof.py) and the [joint comparison](design.md#three-synchronized-receivers). Write C=z0+15s, z=C−20, h=z+Z, U=R²+225−30b+4CZ−40(C+Z)+400 using file column b. At offset x down from top the image range is sqrt(U+2hx+x²). For total span B and rival speed v set
F(x)=v/ci times the increase in this range from zero offset, ci=file c.
Set N=F(B), r=(B²+2Bz−N²)/(2N), D(x)=F(x)−(sqrt(r²+2zx+x²)−r).
Any surface or submerged direct point, free emission time, constant v in [1450,1550] m/s. Independent errors per station and explanation, 0.10 m Euclidean and 100 µs per stamp including clock. L=0.2(1+v/ci)+0.0004v metres.

Scan B=40 through 55 m in 0.1 m steps. First B with D(B/2)−L strictly positive across seven rows and both speed endpoints wins by the parent convexity argument. Compare 20 m offset at that span and repeat without the limiting row. At the preceding step and 50 m try each row and endpoint as a surface counterexample matching both ends. Require r>z+1 and diameter of D over the entire segment ≤L. Bound sampled diameter on a 0.1 m mesh plus twice the linear interpolation error (step²/8 times v/(ci sqrt(U))+1/r, with the sum inside the product). This covers arbitrary additional stations within that segment. Otherwise leave necessity open. Verify decisive margins by separate high precision calculation and check the parent cutoff bracket. Run python3 -I experiments/hawaii-array/placement.py.
