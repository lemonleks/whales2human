# Can smooth motion of the caller alone give both answers?

27 December 2026 · additional check specified after the [primary score](output.txt). Both blocks admitted a constant horizontal gap separately. Our piecewise linear counterexamples have abrupt turns. Try to remove these turns and the clock reset between blocks together.

Hold h = 10 m at all 13 marks. Use the same t and y convention as the [plan](plan.md), now centred once at 2609. Minimize the maximum absolute range residual across both blocks over one intercept c and one rate d in [−0.075,0.075] m/s. Include the first mark so its residual magnitude is |c|. Compare with 1.5 m. Also solve separately per block even if the global fit fails. No sensor interpolation or claim about tag attachment in the unobserved bridge.

Keep B horizontally still. Around each +7 endpoint use a symmetric excursion of A, half-width w equal to the smallest time to any other knot of the plan (including +2 and the other anchor's −5). Check disjoint supports. At signed time u from that endpoint put

    h = 10 ± (w / π) cos²(π u / (2w))     for |u| ≤ w

Else h = 10. This joins at zero velocity, peaks at 0.5 m/s and has acceleration magnitude at most π/(2w) m/s². Test for opposite slant range changes at all four calls with the same clock, marks and local prehistory. Report any misses and acceleration costs. Independently solve the clock by eliminating the intercept using all pairs. These are possible paths under the assumed horizontal cap, with no claim that the accelerations, clock, travel relative to heading or direct paths are realistic.
