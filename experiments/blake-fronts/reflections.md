# Can one synthetic launch pass the same screen?

Yes. In 19 of the original 22 contexts, one mono waveform sent along
two paths passes the full 192-frame test after replacement and
redetection. Three searches fail. All 22 scenes are public in
[reflections.tsv](tables/reflections.tsv). A scene and its clock
offsets can be different at every trigger. There is no estimate of the
number, location, persistence or likelihood of real reflecting surfaces.

This is a post hoc challenge to source attribution. The original search
had already seen both the 22 selected cases and their matched frames.
The fitted scenes are inputs to this replay. Their parameters are in
metres and radians relative to a hypothetical origin. They need only
establish existence. The replay verifies the geometry and reruns the
donor search, including the failures. It does not optimize the scenes
again. No additional opportunities were selected on the later 26 s tests.

## Reproduce

From this directory use Python 3.12 with the [same dependencies](requirements.txt).
Keep the 18 FLACs in the nine parent file pairs locally. Look up both
stations by the file keys of the parent rows in [events](tables/events.tsv)
using the [recording index](tables/recordings.tsv.gz).
The public mirror URL is given by [verify.py](verify.py). The program
uses no network and saves no waveforms.

```sh
python3 -IB reflections.py /data/FLACs
```

Expect 19 of 22, on four dates. The printed columns are case, number
screened, full trials, donor frame, sign, local and two opposite native
frames. Dashes mark a failed search. The three failures are A2385862,
B6101735 and B6985192. No extrapolation to unsampled material is justified.

## Construction

1. Put the point at (0,0,z), its image at (span,0,w) and the two
   receiver corners at (ax,ay,0), (bx,by,0) in local then opposite
   order. Use the perpendicular bisector as the plane. Rotate each
   calibrated array by its local yaw as in [the replay](reflections.py).
   Keep the corner and image on opposite sides and check the broken ray
   against the image distance for each phone. Heights from −1 to 868 m
   allow the arms to extend below the corner. Use constant 1500 m/s.
   Treat the earlier opposite-station arrival as direct. Use its group
   to label the local direct component. Check corner bearings to 6°.
   Fit a free intercept per recorder by the mean difference between
   the two measured frames and their travel times. Require both corner
   time residuals within 64 frames.
2. Within the held block find all primary local peaks assigned solely
   to that direct group. Exclude the 22 parent trigger indices and any
   donor with another trigger strictly within 192 frames. For each
   donor take 129 corner-channel samples centered there with Tukey .4.
   Test reflection factors −.8 then +.8, in time order within sign.
3. At each microphone shift by the corresponding spherical travel time
   and fitted intercept. Interpolate by normalized sinc(x) times
   cos²(πx/48) for |x|<24 frames, zero elsewhere, with gain the reciprocal
   of distance. Render 384 frames at the common local peak and at each
   opposite mark separately. Scale both arrays by the same factor to
   match the original local peak's 12-frame difference energy at the
   synthetic maximum. Skip a local maximum displaced by more than 48
   frames or a mix reaching 1−2⁻²³ in absolute value. Round to PCM24.
   First require the isolated mixture to pass the strict local test
   with the selected pair of directions.
4. Multiply the original pressure in each distinct replacement window
   by one minus a Tukey .35 taper. Add the scaled copies and round to
   PCM24. Process the entire two minutes (one per recorder) from peak
   detection through all matching rules. Verify unchanged training
   memberships. Require a strict local split in the original groups
   and both unique opposite matches, each of the three peaks within
   48 frames of its original. Stop at the first success. The held
   templates remain those of the field context. Surrounding pressure
   outside the replacements remains present.
