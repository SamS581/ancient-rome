# CP30 — source-anchored Caelian/Claudianum substructure context (candidate)

## Chronology and source evidence

The Temple of the Deified Claudius was begun after 54 CE, repurposed
by Nero and completed/rebuilt under Vespasian. The monumental
platform is thus plausible in the chosen ca.95–96 CE snapshot.
The [Roma Capitale source](https://www.turismoroma.it/en/node/1137)
reports a roughly 180×200m platform, eastern brick wall with
alternating curved/rectangular niches and reuse of the Neronian works.
The primary architectural survey by Alfonso Ippolito,
[Modelling the wall surfaces of the Temple of Divine Claudius in Rome, 2009,
pp.77–83](https://dsdra.web.uniroma1.it/sites/default/files/Disegnare%2038_2009_0.pdf#page=77),
reports the north attached rooms and brick structure; western
vestiges show a double order of rough-hewn travertine arches.
Its measured geometric analysis specifies 0.592m module,
7.104m lower order, 3.552m clear span and module-height capital.
Only these scale parameters are reused; exact extant survey
geometry, images and texture are not copied. The platform
is neither a generic repeated city facade nor claimed complete ancient
reconstruction.

The [Stanford Forma Urbis fragment 5h](https://formaurbis.stanford.edu/fragment_5h.html)
records long garden-strip interpretation and use of the massive platform;
the Severan-era antiquarian drawing includes disputed temple design.
Stanford describes a west-facing temple while Roma/Sapienza describe
north-facing. **No upper temple building is reconstructed** in this pilot.
No assumed active Neronian fountains in the late-Flavian phase.
The hedge interpretation is plausible but exact botany, number,
positions and form are not measured. No copied proprietary photos or
modern building textures.

The [1992 Richardson topographical dictionary](https://romaarcheologiaerestauroarchitettura.wordpress.com/wp-content/uploads/2020/07/idoc.pub_l-richardson-jr-editor-a-new-topographical-dictionary-of-ancient-rome-johns-hopkins-university-press-1992pdf-1.pdf#page=116)
gives 200m wide ×180m deep, terrace near 50m ASL; the modern
documented archaeological Colosseum surface is near 23m ASL
([2026 archaeological works report](https://www.finestresullarte.info/en/news/colosseum-inaugurated-the-new-layout-of-the-southern-ambulatories)).
The work deliberately uses approximate platform top +26.57m above
the inherited local zero and toe +11.57m, consistent with large
retaining walls around 15m in places per
[The Making of Medieval Rome, p.34](https://api.pageplace.de/preview/DT0400.9781108985574_A45557577/preview-9781108985574_A45557577.pdf#page=34).
The exact ancient grade and wall height by side are not known and
the modeled slope is an explicit inferred transition.

## Plan registration

The exact 1893 Lanciani retrospective map is public domain and
[Commons record explicitly marks it public domain](https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Colosseum.jpg).
Its original 2.48 MB image SHA1 matches publisher metadata;
the adjacent 1901 Caelian panels [35UR](https://commons.wikimedia.org/wiki/File:Forma_Urbis_Romae_Lanciani-35-UR.jpg)
and [36UL](https://commons.wikimedia.org/wiki/File:Forma_Urbis_Romae_Lanciani-36-UL.jpg)
are also PD and verified exact hashes (see anchor JSON). Source
raster shows many periods; only selected Claudianum plan ink is
used, not all surrounding ancient/modern buildings. The western
arcade position is approximately associated with former Claudianum
structures beside Santi Giovanni e Paolo, but no modern churches,
later walls or excavation remains represented.

Fit nominal Colosseum 189×156m ellipse using 16 manual trace picks;
16 alternating held-out cartographic picks have median 2.383px
(0.786 nominal m), max 7.315px. This **is not absolute geographic
accuracy**. Independent comparison of previous atlas's Meta Sudans
center differs by 7.844m; old selected fountain is left untouched.
NE platform approximate local (139.17,-100.53). Near-north line
and eastern line residuals in nominal metres .129 and .561 median
describe model fit to digitized ink only. Other corners extrapolated
using reported platform extent 200×180m. Eighteen source-relative
north room centers and five east niche centers were picked from
visible ink; all widths, roof elevations, exact openings and
phase/use details remain inferred. No measurements from the map
are treated as geodetic position.

Reproduce with:
```sh
python cp30_claudianum_anchor.py
python cp30_claudianum.py >proof/cp30-candidate/geometry.json
```

## Physical context and checks

The candidate adds the bounded platform, real thick retaining walls
and core, 18 north chamber-volume locations, actual 5 east recesses
(three curved plans, two rectangular), and only eight double-order
west bays (16 openings) near the documented remains, not repeated
across the entire unknown perimeter. West clear span and lower order
follow the measured modules; upper order, exact locations and
complete lower repeat are inferred. Source-north chamber entrance
shape is interpretive and not navigable (actual finite recess and
backing). Niche height/width profiles and use under Vespasian are
uncertain. All new architecture stays outside the enlarged Colosseum
terrace bounds. Bounded grade grid smoothly climbs toward the toe
using the approximate base height, preserving the original valley
walking ground. Low irregular hedge clusters are purely illustrative
garden context. Original CC0 material source bundles from CP7 used
as generic stone analogues, procedural brick and terrain originals.

Isolated build: 27,758 vertices / 45,836 triangles, 8,184 terrain
grid top vertices, 288 inferred foliage cluster solids. Predeclare
54 actual support or recess rays (18 north, 5 east, 16 west,
15 platform top), 15 ground-terrain contact checks, 9 source-terrace
ground support and horizontal camera path clearance, and unchanged
previous physical rays. New views from an actual original southern
Colosseum terrace at existing eye height, not a claim of historical
walking access onto the Claudianum.

New first candidate and separately rendered hidden-only baseline
must use precisely the same view, shared geometry options, raw
640×480 8 max samples, one thread, same daylight. New camera has
no exact old archive. Start with base CP11 selected flags
--variant cp5 --context --cp8-paving --gatti-context, toggle only
--claudianum-context. No dependency on rejected CP29, CP12, Ludus
or CP6 context. Existing selected CP28 unaffected. Daylight
illustrative sun elevation 37°, azimuth -115°, exposure -.45,
sun-energy 2.8, world-strength .31, 4/2 bounces.
Only select optional if actual comparison shows visually meaningful
coherent surrounding context without source overclaim. Independent
translated view after first visual gate, no matched translated baseline
unless separately rendered. No actual render yet.

First actual invocation stopped before the physical checks and render:
the intended model/audit injection had not matched the exact existing
single-quoted Blender mesh-count statement. The missing audit key
triggered an immediate KeyError. Corrected integration now explicitly
adds all independent context mesh batches before mesh instantiation
and registers the matching audit. Original failed invocation preserved.
No ray coordinates, tolerance, source geometry or actual comparison
settings changed. No corrected actual yet.

## Actual result — experimental only

Corrected actual physical gate passed all 54 original recess/top
probes (maximum distance error 0.0000141m against **modeled**
geometry, not archaeological error), 15 inferred terrain contacts
(maximum interpolation deviation .0672m), 9 actual southern terrace
support probes (eye clearance 1.64996–1.65169m) and straight eye
path checks. All prior physical checks unchanged. First actual
raw 640×480 8-max render completed in 24.25s. It fills the southern
horizon with a physically grounded source-constrained platform.
However the view still looks like a long generic brick strip with
repetitive apertures and a smooth bare slope; not a convincing
scene-wide realism improvement. Do not select this experimental
candidate. No same-camera baseline or translated image was rendered
because the first visual gate was insufficient; do not imply an
actual paired visual comparison. The selected CP28 main remains
unchanged. Retain this independently verified historical context
geometry for subsequent more consequential physical reconstruction.
