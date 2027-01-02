# Can the arrivals share a launch?

These are necessary conditions. There is no assumption of a whale species, identity, terminal speed or stationary range. The provenance and unit-vector convention are in the README. All frame numbers are zero-based at 16000 Hz. The exact checks use decimal vector entries as directions after normalization. Their norms are between 1−2×10⁻⁹ and 1+2×10⁻⁹. Input values are measured or estimated. The rational checks certify the implications of the input bounds, not physical accuracy of a sensor.

## Model

Point receivers are fixed across a comparison. Measured physical rays may differ from their tabulated directions by 6° each. The actual up vector within one receiver may be tilted by up to 3° from the tabulated vertical, common to its two rays. Each pressure landmark may miss its arrival by 4 ms and clock rates may differ from nominal by 1%. A larger and a smaller bound on a nonnegative observed gap g in ms are

    plus(g)  = (g + 8)/0.99
    minus(g) = max(0, g/1.01 − 8/0.99).

Across stations a constant clock offset is irrelevant. Noise bias or a pulse whose propagation selects very different features can violate the landmark assumptions. The two inferred maxima use angular templates learned from other pulses. The assumption that a true arrival here lies inside its template cone is separate from how well an empirical response model fits.

Assume geometric acoustics in a stationary medium with sound speed c(z) depending only on depth. No currents or lateral or inclined reflections. Specular horizontal reflections and turns are allowed. The conserved horizontal slowness magnitude p is cos(e)/c at elevation e from the horizontal. See [NOAA, ray tracing](https://repository.library.noaa.gov/view/noaa/44989/noaa_44989_DS1.pdf#page=46). Horizontal bearing is constant. Horizontal speed is p c². We use 1400 ≤ c ≤ 1600 m/s except where explicitly narrowed. All positive-range rays to a given point have the same horizontal bearing. A horizontal or vertical turn does not delay a pulse by an arbitrary dwell.

## Two bearings rule out one launch

Let a,b be nominal unit rays, z actual up and z₀ nominal up. If the true rays have a common horizontal bearing they lie in one vertical plane. The components of a,b perpendicular to that plane then have size at most sin(6°). Resolve the projection into in-plane horizontal and out-of-plane coordinates. It follows that

    |z · (a × b)| ≤ 2 sin(6°).

For w = a × b the left side is at least |w_z| cos(3°) − ‖w_xy‖ sin(3°). It suffices to check a single scalar inequality. The certificate handles norms before division and uses rational alternating Taylor enclosures for sine and cosine on [0,70°], with 3.1415926535 < π < 3.1415926536. Squaring is done only after checking signs. Both receivers independently fail this condition in every primary event except A2654384. “Independently” means either receiver suffices for the geometric inequality. The choice of arrivals and the training data are shared.

## Two separate launches by a moving point

This part asks about **two** launch events, each represented once at each receiver. Even a permutation of their identity between stations leaves the absolute observed gaps unchanged. There can be several propagation routes. At one instrument let a feasible upper bound on the magnitude of the true elevation be E and the actual horizontal angle be φ. For sin φ in absolute value we use a positive lower bound σ. Start from the preceding determinant lower bound and subtract 4 sin(3°) for the two ray errors. This follows by the triangle inequality and the length of a chord of a unit sphere. Horizontal projection lengths are at most one. A nonpositive result gives no certificate at this receiver.

For a launch at horizontal range r the acoustic time in ms is in [a r, b r] with

    a = 1000/1600,     b = 1000×1600/(1400² cos E).

Indeed p ≥ cos E/1600 and the horizontal speed lies between 1400² p and 1600. For two horizontal ranges r,s, the displacement d between launch points satisfies

    d² ≥ r² + s² − 2u r s,     u ≥ sqrt(1−σ²) ≥ cos φ.

In particular the absolute difference in acoustic times is ≤ Kd if both b r − a s and b s − a r are ≤ Kd. One upper bound K in ms/m uses

    K = b                                         if u b ≤ a
    K = sqrt((a² + b² − 2abu)/(1 − u²))            otherwise.

For the first line subtract (b r − a s)² from b²(r²+s²−2u r s). Both remaining terms are nonnegative for nonnegative r,s. The second follows from the same quadratic comparison by the positive semidefinite test, also checked with rational arithmetic. The numerical implementation bounds u and b upwards and rounds K upwards to 0.001 ms/m.

Let S bound the smaller observed gap from above, L bound the larger from below and K_A and K_B denote the corresponding local and remote limits. If T is the nonnegative separation in launch times, then

    T ≤ S + K_A d,     T ≥ L − K_B d.
    d ≥ (L−S)/(K_A+K_B).

An emitter of speed v in m/s covers at most vT/1000 metres. Inserting the lower bound on d in 1000 d/(S+K_A d), which increases with d, gives

    v ≥ 1000 (L−S)/(K_A L + K_B S).

This fails gracefully at L ≤ S or zero angular margin. It cannot cover a model where the two tracks use the **same** emission or the marks at different instruments represent different events. A separate bearing exclusion handles one launch. An arbitrary lateral reflector, time-varying propagation, an instrumental transient, different mark assignments or larger errors can defeat these assumptions.

## A2654384. Why a steep ray has to travel up

The sole bearing exception uses the same stated angle, time and rate errors. Add two conditions on the arrival side at A. The earliest possible horizontal reflecting interface **above** the array is at least 800 m higher and the water-speed ratio M/m never exceeds 1.045, where M ≤1600 m/s is the maximum speed and m the minimum. The [BLE cast](https://service.rvdata.us/data/cruise/AR40/fileset/609583?download=1) from 27 October 2019 is an illustration, six days early. A strong internal reflector close to the receiver is allowed by a more general model and can invalidate this argument.

Suppose the two arrivals were one launch. Their nominal elevations at A are 36.301° and 7.516° and their separation exceeds 29.93°. At a shared horizontal bearing the steeper elevation E lies in [27.30,45.31]°, the shallower l in [−1.49,16.52]°, and E−l ≥17.93°. Then |l| ≤ E−17.93° and

    p_L/p_H = cos l / cos E ≥ cos(9.37°)/cos(27.30°) > 1.110.

The ratio cos(E−17.93°)/cos E is increasing in E. Both p are positive. Trace the high ray H backwards from the receiver. It starts upwards and cannot turn by refraction since p_H M ≤ 1.045 cos(27.30°) < 1. If it were to reach the emitter before any reflection, it would be monotone in depth. The low ray L must traverse every depth between these same endpoints at least once. Horizontal distance per metre of vertical travel equals pc/sqrt(1−p²c²), strictly increasing with p at a fixed depth. L would traverse strictly more horizontal distance, contradicting a shared endpoint. This argument also permits extra reflections or turns on L.

Consequently H must reach a reflecting interface. Its vertical speed is at most M sqrt(1−(cos(45.31°)/1.045)²) < 0.75 M, so T_H > 800/1.2 = 2000/3 ms. For the common horizontal distance R,

    R ≤ p_H M² T_H,     R ≥ p_L m² T_L,
    T_H − T_L ≥ (1−1.045²/1.110) T_H > 3595/333 ms.

The last fraction is 10.7958 ms. The two nominal local peaks are only 2 frames apart, giving at most 1625/198 ms or 8.2071 ms. Even if the nominal gap were 2 ms the maximum 1000/99 ms is smaller than the required delay. Thus a single launch fails **at A alone** in this model. No emitter depth, station spacing or common clock is needed. This inequality does not exclude two launches by one animal.

A second, weaker check uses only B. The steeper arrival leads by 352 frames, or >13.7 ms after uncertainties. By the same angle calculation the slowness ratio exceeds 1.033². For H to beat L anywhere in a horizontal water column, M/m must exceed 1.033. The rational exclusion at A uses neither this numeric search nor the measured cast.
