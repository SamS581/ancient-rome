# CP11 — independent source-constrained perimeter context (candidate)

CP10 jointly demonstrated genuine physical road, five rounded stone
cippi and a documented north portico, but that option also loaded the
previously unselected and uncertain Ludus Magnus model. **CP11 begins
directly from selected CP8** and does not import, load, or depend on
the disputed Ludus model. It tests only the Gatti evidence-backed
eastern perimeter road, probable modest widened public area, original
seven-pier northern frontage and the five measured-profile cippi.
Original CP5 remains the exact reproducible default; optional CP8
paving stays enabled in the candidate and matched baseline.

## Historical source distinction

Public-domain Giuseppe Gatti, *Notizie degli scavi di antichità*
(1895), independent [p.101](https://archive.org/download/notiziedegliscav1895accauoft/page/n104.jpg)
and [Fig.1 p.227](https://archive.org/download/notiziedegliscav1895accauoft/page/n232.jpg)
visually inspected. Report evidence: travertine pavement 17.70m
wide from the column plinth, immediately adjoining a polygonal
volcanic-stone road, 4.50m exposed with wider area possible but not
measured; five cippi 1.75×.76×.60m, rounded crest, eight inward sockets;
late-first-century brick engaged semi-column portico, original 7
piers (five central), later added piers encroached on road and are
excluded, rear wall 7.10m beyond line. Attribution to Baths of Titus
probable but not certain. The official
[PArCo site description](https://colosseo.it/evento/famu-colosseo-evento-gladiatorio/)
also confirms the east-side road and cippi.

The [historic plan graphical registration](proof/cp10-gatti-anchor.json)
and [marked public-domain original plan](proof/cp10-gatti-plan-picks.jpg)
are retained and reproducible with `cp10_gatti_anchor.py` and original
page sources. Its reserved original structural-mark shape residual
0.462m median and 1.377m max describes fit to the **nominal CP5
ellipse**, not modern GIS or exact ancient dimensions. The 5 cippi
nearest nominal bay fractions ~3.485, 3.98, 4.5, 5.01, 5.465 support
replacing only the matching three old posts and adding two. Rounded
profile/overall dimensions evidenced; exact socket width/depth and
placement within the stone remain inferred. No claim about the
full ring count or mechanism, and no invented rope/rail.
The original 7 pier centers approx sourced; central 4 arch volumes
and lower backing depth model the documented first-century portion.
End piers are isolated rather than assuming unproven arch closures.
No entire Bath complex or adjacent Ludus environment is silently
imported. The approximate date remains late-Flavian ca.95–96 CE.

## Physical scope and material

The independent generator creates 6,972 individually physical basalt-like
polygonal stones in a bounded 6.4m interpreted perimeter band and
limited east-side widening near the source fragments; north roadway
extends in front of the actual documented portico. Neither width
beyond 4.50m nor complete public-area pavement plan is measured.
A narrow, softly graded compact-mineral shoulder has 453 small
mesh cells, expressly an illustrative road transition, not an ancient
terrain survey. No guessed broad plaza shape reaches into the former
Ludus hypothesis. Seven original pier anchors with four central actual
arches, finite barrel-vault shells and rear wall preserve the documented
structure and inferred physically plausible roof. 5 stone cippi have
40 actual inward geometric sockets. CP5's existing 80-pillar baseline
is unchanged except under this optional flag; the three special old
post mesh groups are separated and restorable without changing their
original vertex arrays, material mapping or RNG.

The road surface has real physical beveled stones and modestly muted
dust-toned mineral variation. Licensed photo analogues from CP7
[Stone Floor](https://polyhaven.com/a/stone_floor), Dimitrios Savva,
and [White Sandstone Blocks 02](https://polyhaven.com/a/white_sandstone_blocks_02),
Rob Tuytel, both [CC0](https://polyhaven.com/license), hash-verified
individual interior samples; the materials are not a measured
ancient volcanic stone or travertine scan. Brick, lime-plaster and
terracotta finishes are original physically shaded analogues, source
brick construction supported, exact finish inferred. No projected
modern paving/brick pattern photos of Rome or proprietary sources.

Isolated finite/index geometry passed: 132,688 vertices and 232,586
triangles for this independent context, no Ludus. Candidate and
matched baseline use exact selected CP8 hero camera pose from the
CP10 test, and a newly chosen east-southeast illustrative daylight
direction (same for both), which avoids the extremely dark former
east-side shadow. A second +walk displacement remains the same
previous CP10 translated camera. Twelve raw samples are planned for
more useful physical evaluation. Actual physical validation keeps all
1,852 prior CP8 tests, plus 101 road, 100 eye-segment, 69 north-road,
4+4 portico openings/backing and 40 cippi socket-depth rays. Both
hero eye-height checks remain.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --gatti-context --compare-gatti --gatti-second-view --render \
 --view gatti-road-portico --out out/cp11 --width 640 --height 480 \
 --samples 12 --threads 1 --sun-elevation 37 --sun-azimuth -25 \
 --exposure -.65 --sun-energy 2.8 --world-strength .40
```

A/B only changes the independently added source-backed road, cippi
and portico. Baseline restores original split cippi and excludes
all new Gatti surfaces. The exact matched baseline comparison will
not be conflated with earlier darker CP10 pixels (different sun).
This scope remains unselected before actual physical and visual
verification. The city is still incomplete, not a finished
historical or lifelike experience.

## Actual result and scoped selection

All three native Cycles eye-height images completed, with identical
candidate and baseline daylight parameters at the same position. The
translated candidate is 2.59 m away and still resolves the paving pattern,
cippi and distant original portico interpretation as solid 3D. Visible road
surface replaces the featureless earth of CP8; however the adjacent city is
largely absent, the surfaces are too uniform and the raw 12-sample noise
is emphatically not photorealistic. This is a **selected optional local
historical context**, not a claim of complete Roman street appearance.
The base CP5/CP8 geometry remains available without the Gatti flag.

All prior 1,852 physical probes passed, with 101/101 perimeter ground
hits (99 actual new volcanic stone hits), 100/100 clear walking segments,
69/69 northern ground hits (63 stone hits), four distinct arch openings
and four backing hits, 40/40 recessed socket depth rays (0.09376–0.09440 m),
two validated eye heights (1.644 and 1.642 m), and zero mesh corrections.
12-sample raw render times 28.06s/25.10s/23.62s, one CPU thread; exact
parameters, file hashes and no-Ludus assertion in decision.json. There
is no independent ancient photograph against which to validate pixel
appearance; all local visual evidence is qualitative physical A/B.

- [Matched CP8/CP11 and translated CP11 images](proof/cp11-candidate/comparison.jpg)
- [Physical audit](proof/cp11-candidate/physical-audit.json)
- [Matched baseline audit](proof/cp11-candidate/gatti-baseline-audit.json)
- [Decision and hashes](proof/cp11-candidate/decision.json)
