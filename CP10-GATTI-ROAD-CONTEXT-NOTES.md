# CP10 / CP9B — original 1895 evidence and coherent ground approach (candidate)

The CP9 actual experiment proved geometry but exposed an unconvincing
blank plaza and poor visual connection to the Colosseum. CP10 tests a
physically coherent *source-anchored public roadway, corrected near
cippi, and documented northern portico*, not another invented urban
skyline or composition-only adjustment. The prior Ludus model remains
a clearly optional late-Flavian hypothesis. CP8 on main is unchanged.

## Primary excavation and provenance

The official [PArCo archaeological site description](https://colosseo.it/evento/famu-colosseo-evento-gladiatorio/)
directly identifies the petrified road outside the east travertine
terrace and surviving cippi, between the amphitheatre and Ludus Magnus.
Crucially, Giuseppe Gatti's **original 1895 Notizie degli scavi di
antichità**, printed p.101, was recovered from the [public domain
archival scan](https://archive.org/details/notiziedegliscav1895accauoft).
The [original p.101](https://archive.org/download/notiziedegliscav1895accauoft/page/n104.jpg)
was visually checked where OCR digits were unreliable. It reports:

- 17.70m travertine paving from the engaged-column plinth; beyond,
  4.50m exposed road of large polygonal volcanic paving stones, total
  width unmeasured, and a likely wider public piazza.
- Five actual cippi at arches XXIII–XXV, height 1.75m × width .76m ×
  depth .60m, rounded semicircular cap, mean separation 3.40m,
  eight rectangular inward sockets.
- The May excavation reports brick piers and engaged brick half-columns
  north of the amphitheatre, first 29.50m from the northern entrance,
  stone bases and a backing wall 7.10m beyond the pier line. Similarity
  of arch/column proportions to the amphitheatre is stated qualitatively.
- The updated June report pp.226–227 gives 7 original piers including
  two offset endpoints, 10m end separation and 4.30m between central
  piers. Later additions intruding into the public road are explicitly
  excluded. Attribution to Baths of Titus remains probable, not
  certain. No uncertain full bath superstructure or later added
  gallery is reconstructed here.

The original [Fig.1 p.227 scan](https://archive.org/download/notiziedegliscav1895accauoft/page/n232.jpg)
is an old archaeological plan, not a current survey. A trace at
native image resolution identifies outer structural marks and original
7 pier centers, 5 cippi and excavated road-fragment patches. Fit to
the nominal Colosseum ellipse using only 8 of 16 selected structural
marks yields 11.0288px/m; the 8 reserved mark residuals to the
idealized ellipse are 0.462m median, 1.377m maximum. These figures
describe **graphic registration to a nominal geometry**, not geographic
measurement precision or exact ancient terrain. The trace and exact
source hashes are preserved in [anchor](proof/cp10-gatti-anchor.json)
and [marked PD original plan](proof/cp10-gatti-plan-picks.jpg).
To reproduce, fetch the two exact source images at URLs above into
`reference/gatti1895/plan-p227.jpg` and `report-p101.jpg`, then
`python cp10_gatti_anchor.py`.

The five cippi diagram picks project to nominal bay fractions
5.465, 5.010, 4.500, 3.980, 3.485. Thus the prior 80-post model lacks
two posts in the actually preserved sector. The candidate changes
only these five, using nominal fractions 3.5, 4, 4.5, 5, 5.5; global
count elsewhere stays uncertain. Their resulting center pitch is
consistent with about 3.4m clear separation (possible reading of the
report; not asserted). The eight actual recessed sockets are modeled
per block, with size/depth/arrangement of individual holes inferred.
No metal barrier, chain, crowd control use geometry or velarium
function is asserted.

## Candidate scope and actual validation

The eastern perimeter road extends immediately beyond original
CP8 terrace with 6.4m interpreted width where only 4.50m was exposed,
tapered limited public-area widening toward the source-anchored
Ludus approach, and continued northern road segment. The broad
public plaza dimensions and surface pattern beyond documented
fragments are explicitly inferred, not a measured site. No new
paving intersects the CP8 terrace or Ludus walls. Original CP9 road
generator is reused as a union; candidate road stones never overlap
two separate independently generated street slabs.

The north portico has seven actual physically modeled brick piers
positioned at the registered plan picks, with actual engaged
half-columns, travertine bases, 4 central arch/vault spans and rear
wall at the reported 7.1m distance. Outer two piers are kept as
unconnected contextual structural ends rather than inventing giant
arches where the plan/report is uncertain. Arch proportions infer a
Colosseum-like lower height from the source comparison, not a measured
elevation. Surfaces are the same documented CC0 mineral/stone
analogue and original brick/lime-plaster/terracotta shader as CP9/CP8;
exact ancient surface finish remains uncertain. No later
painted masonry additions or complete speculative bath/city blocks.

Isolated extended geometry: 13,079 physical road stones, 280,830
vertices / 493,050 triangles in Ludus+road+portico batch group;
portico itself 3,634 vertices / 5,864 triangles; 5 corrected cippi
1,770 additional vertices / 2,760 triangles. Actual validation also
requires 101 road support points, >=85 new road stone hits, 100
consecutive eye clearance segments, 4 clear arch/corresponding
rear-wall hits, 40 actual socket recess ray-depth tests, and both
camera ground-height checks. All existing CP8 and CP9 tests are retained.
Exact original CP5 terrace vertex/face arrays match after
adding the optional split; only the overlapping three prior cippi
are separately named for exact restoration, RNG and grouped vertex
counts preserved. Original CP5 unaffected without the flag.

Three actual A/B views in one bounded scene are predeclared: candidate,
matched CP8 baseline hiding Ludus+Gatti geometry and restoring the
three old cippi, then translated candidate along the actual eastern
road. Both hero cameras at 1.65m nominal eye height, road-centered,
Colosseum and actual north portico within the same scene. New physical
context is not an arbitrary framing-only fix. No exact ancient date/time
for light.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --ludus-context --gatti-context --compare-ludus --gatti-second-view \
 --render --view gatti-road-portico --out out/cp10 --width 640 \
 --height 480 --samples 8 --threads 1 --sun-elevation 32 \
 --sun-azimuth -135 --exposure -.65 --sun-energy 2.8 --world-strength .40
```

Actual rendered validation pending; candidate unselected.

## Actual matched and translated result

All three actual un-denoised 640×480 eight-sample views completed,
one CPU thread. Candidate 17.99s, CP8 baseline 18.17s, translated
18.73s; displayed peak 1206.38 MiB, zero mesh validation repairs.
Exact camera/illumination/sample parameters for fixed A/B are
independent of the translated image.

All previous CP8 and CP9 physical checks passed; 101/101 new road
support points and 99 actual new perimeter road stone hits, 100/100
clear eye segments, four portico clear openings plus four rear wall
hits. 40/40 actual cippi recessed-socket depth rays hit the physical
stone backing at depths 0.09376–0.09440m. Exact new camera eye
heights are 1.644 and 1.642m above actual road surface. Socket depth
is geometry validation of our inferred detail, **not** proof the
ancient sockets had this depth.

The fixed candidate visibly replaces the previously bare foreground
with articulated polygonal road, more complete rounded stone cippi
and the distant physical portico. The translated view confirms the
actual 3D road/cippi/architecture. This is a genuine localized
improvement in physical connection to the known excavated road;
the remainder of the environment is visibly sparse, dark and noisy,
and not lifelike. The current architecture is incomplete; portico end
conditions and source-specific ancient finishes remain uncertain.
The Ludus hypothesis is outside this hero camera but still included
by the existing optional `--ludus-context` flag, and is not
independently selected. Keep earlier CP8 selected until scoped
selection can separate these candidate parts.

- [Actual three-view comparison](proof/cp10-candidate/comparison.jpg)
- [Original candidate](proof/cp10-candidate/gatti-road-portico.png)
- [Original CP8 baseline](proof/cp10-candidate/gatti-road-portico-cp8-baseline.png)
- [Original translated view](proof/cp10-candidate/gatti-road-translated.png)
- [Actual physical audit](proof/cp10-candidate/physical-audit.json)
