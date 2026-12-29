# CP6B candidate — physically articulated terrace/approach

The first CP6 matched actual context trial on the optional branch was not
selected. Its overly smooth slopes obscured most architecture from the
east-approach view. This second candidate deliberately retains the exact
Baths of Titus plan anchor, reported 18 m rise, CP5/CP3 architecture and
existing candidate stair metrics, while testing a more plausible
human-scale structural frontage.

Historical sources remain the
[Capitoline archaeological authority](https://www.sovraintendenzaroma.it/node/2316),
[Stanford's Forma Urbis research](https://formaurbis.stanford.edu/fragment_110.html)
and the public-domain Lanciani sheets registered and documented in
`CP6-BATHS-CONTEXT-NOTES.md`. Stanford identifies monumental access
stairs faced by a vaulted portico, partly visible today, and an elevated
terraced platform. This supports a structural lower approach hypothesis,
but not our exact arcade number, height, detailed retaining configuration,
elevation or material. The competing Palladio layout and multiple periods
remain explicitly uncertain.

The atlas's hachured hill foot is now used as a **shape guide** with nine
manually picked points. It is a nineteenth-century composite map,
not an authentic ancient contour survey. The terrain threshold follows
the asymmetry of the mapped slope foot instead of the previous uniform
straight rise; its inferred surface has meter-scale undulations and
bounded adjustments to leave the actual foreground route and lower
corridor open. The reported 18 m overall rise remains, but significant
structural retaining surfaces are left exposed. Twelve inferred
physical lower vaulted corridors and two intermediate retaining shelves
break up the smooth hillside, with a concrete/stone/brick-compatible
mass, real piers, solid vault shells and shadow-bearing geometry. These
are one plausible arrangement, not independently excavated original
facade modules. An explicitly interpreted paved forecourt of 667 beveled, staggered irregular solid
stone cells establishes a human-scale arrival surface; 47 small
irregular rock solids and 24 sparse physically modeled shrubs occur
only along the inferred flanks away from the route, not as identified
historical exposures or species.

The approximate contextual view, stair-foot and terrace walking-height
cameras are separate. At the terrace view, a **CP5 baseline without the
stair/terrace** would not have a walkable surface at that height, so it
is not a valid physical navigation baseline. Use the prior CP6 context
as comparison instead. At the earlier context camera, compare the
candidate against the exact preserved CP6a actual image and prior
CP5 baseline. No photometric historic photograph exists.

Isolated finite/index test passes with 111,871 vertices and 113,336
triangles. The newly modeled lower frontage does not alter the known
stair layout/probes. Actual Blender geometry ray checks and actual
view comparisons remain pending. Main remains CP5.

Predeclared command using the prior CP6 context camera/sample/light:

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --baths-context \
 --baths-refined --render --view baths-approach-context --out out/cp6b \
 --width 640 --height 480 --samples 8 --threads 1 \
 --sun-elevation 32 --sun-azimuth -105 --exposure -.65 \
 --sun-energy 2.8 --world-strength .31
```

The optional flag `--second-baths-view baths-stair-foot` renders the real
stair-foot viewpoint from the same loaded physical candidate, and if feasible the terrace viewpoint rather than claiming the
rear building/garden is visually proven from an occluded composition.

## Actual physical candidate outcome (unselected)

Two original Blender/Cycles walking-height views completed, 640×480,
8 samples, one CPU thread; no denoising. Render durations 22.12 and 32.55
seconds; displayed peak 1042.54 MiB. No mesh validation corrections.
All previous 1,099 physical checks and all 250 route ground, 249
eye-height route segment and 119 stair/landing/top checks passed.

The new context image has the exact camera and light settings of
the CP5 and CP6A earlier context images. The second stair-foot view is a
different pose, not a matched baseline. It confirms the physical ascent
and the actual new vaulted lower frontage, but blank expanses of masonry,
geometrically regular arches, simplified parapets and considerable raw
sample noise remain obvious. Context is more coherent than CP6A's
unbroken artificial earth slope, but does not meet the realism target.
The approximate Baths hypothesis remains **unselected** on this
optional research branch; CP5 on main is unchanged. A reconstructed
terrace roof/interior, validated comparative architectural detail and a
substantially better foreground surface rendering are still required.

- [Comparison grid](proof/cp6b-candidate/cp6b-comparison.jpg)
- [Original context pixels](proof/cp6b-candidate/baths-approach-context.png)
- [Original stair-foot pixels](proof/cp6b-candidate/baths-stair-foot.png)
- [Actual physical audit](proof/cp6b-candidate/physical-audit.json)
