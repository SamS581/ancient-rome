# CP9 — optional coherent eastern late-Flavian approach (candidate)

The selected CP8 scene has a visible but sparse horizon outside the
travertine terrace. CP9 tests actual neighbouring architecture and ground
transitions using the identified **Ludus Magnus** east of the amphitheatre,
not a fictional skyline or a later Roman city snapshot. The CP5 base and
CP8 optional pavement remain unchanged.

## Chronology and archaeological constraints

- [Capitoline archaeological authority, Ludus Magnus](https://sovraintendenzaroma.it/node/2335)
  establishes construction under Domitian (81–96 CE), the site east
  of the amphitheatre, rectangular court, travertine columns, corner
  fountains, elliptical training arena and surrounding rooms. An entrance
  from the north is known; a west entrance toward the amphitheatre is
  probable but not preserved. Southern half is still beneath modern
  buildings. These are scope constraints, not a source of known elevations.
- [Parco archeologico del Colosseo, historical exhibition](https://colosseo.it/en/digital_exhibitions/spectacles-colosseum-arena/)
  describes two-storey ranges, Doric-like travertine colonnades, 14
  known rooms about 20 m², and a major Trajanic restoration and
  1.5 m portico-floor elevation change, while the arena remained at
  its Flavian elevation. Our approximate date is **95–96 CE**, before
  this Trajanic rebuilding. We do not transfer later visible wall/portico
  dimensions or exact floor offsets to the earlier phase.
- [Stanford Digital Forma Urbis Romae project, fragment 6bcdf](https://formaurbis.stanford.edu/fragment_6bcdf.html)
  outlines the courtyard, multi-storey room rows, colonnade, corner
  fountains, elliptical arena and two axial ceremonial entrances.
  It explicitly notes the map displaced the site by ~15m east, so
  the Severian diagram is not a geodetic anchor or direct Flavian plan.
- [G. G. Fagan, *Training Gladiators: Life in the Ludus*](https://brill.com/previewpdf/book/edcoll/9789004283725/B9789004283725_009.xml)
  gives the approximate arena axes 62.15 × 41.45 m; modeled in
  these dimensions as a documented overall arena size rather than
  a survey of its Flavian cavea. Secondary scholarly [Deutsches
  Amphitheater project](https://www.amphi-theatrum.de/1708.html)
  corroborates these arena dimensions. The 1929 Platner/Ashby
  account predates accurate site discovery; Lanciani's placement
  was also rejected in CP6 and is not used.
- [S. Serra / A. Ten, archaeological reassessment](https://www.academia.edu/12189506/Prospetto_del_settore_orientale_della_cavea_del_Ludus_Magnus_in_A_Ten_S_Serra_Ludus_Magnus_dati_per_una_nuova_lettura_in_Scienze_dellAntichit%C3%A0_vol_19_1_Roma_pp_203_215)
  records considerable uncertainty about rebuilding stages. Therefore
  the facade, room sizes, grade, exact ground levels, walls, roofs,
  column dimensions, stairs/cavea profiles, windows, tile count and
  plaster/brick/stone finish are explicit architectural hypotheses.
  No exact ancient building finish or modern ruins are reproduced.

## Location and physical source licensing

Two bounded present-day OSM relations:
[Colosseum 1834818](https://www.openstreetmap.org/relation/1834818)
and [Ludus Magnus 1894844](https://www.openstreetmap.org/relation/1894844)
are mapped archaeological **fences**, not ancient wall surveys. A
robust ellipse fit to the former estimates a current reference-center
and major-axis direction -18.92° from east, with median 0.97m and
maximum 7.54m residual **to the fitted fence, not historical
accuracy**. These semi-axes of 88.85/69.99m differ from the full
ancient amphitheatre and do not replace the established 189×156m
CP5 geometry. The present exposed northern Ludus site extends
approximately local x166–254m / north y78m. The official
[municipal tourism point](https://www.turismoroma.it/it/luoghi/il-ludus-magnus)
is likely an access point, not the ancient arena center. The
[Digital Atlas of the Roman Empire entry](https://imperium.ahlfeldt.se/places/23975.html)
is marked 2000m precision and used only as a broad comparative check,
not exact fix. The reconstructed center (213,37.5)m, 94×82m outer
range and four-degree rotation are our approximate site hypothesis.
Retain raw coordinate subsets, endpoint/version/hash metadata and
transformation in [site anchor](proof/cp9-site-anchor.json). All
source-derived OSM coordinate data in that separate JSON are ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL-1.0; the procedural architectural model is original
interpretation. Run `python cp9_align.py` to reproduce the numerical
fit from the saved subset or fetched full original relation sources.

The northern and southern ancient street alignments are evidenced
generally by the location between Via Labicana and the old street
beneath SS. Quattro Coronati; the surface geometry, width, height
and connecting plaza path from amphitheatre are inferred. No
later Arch of Constantine, Venus and Roma temple, Trajan baths,
relocated Nero colossus, or unrelated unknown district massing
is added. The historical underground connecting passage was a
real connection but is not reconstructed or navigable here.
No source photograph or copyrighted map imagery is redistributed.

## Actual physical candidate scope and predeclared verification

The new model has 52 inferred perimeter room bays/opening recesses,
46 shallow relief articulations, 118 physical two-storey colonnade
supports, four source-supported corner fountain hypotheses,
926 roof edge tile solids, a source-size elliptical arena and
864 physical stepped cavea segments. Exact quantities are procedural,
not archaeological counts. Real stepped roof, full shell/room
walls and actual north/west gate openings replace a simplistic backdrop.
There are 5,666 individual basalt-like road stones and 222
frontage sidewalk solids connecting the existing Colosseum ground
and the western Ludus frontage; this is a bounded hypothetical
walking route, not the historically attested underground passage.
The floor and relief use existing CP8 stone interior derivative
samples, and eight additional source-hashed walk color/height
interiors from the same CP7 Poly Haven [Stone Floor source](https://polyhaven.com/a/stone_floor),
[CC0](https://polyhaven.com/license). The road color is a muted
volcanic-stone analogue from luminance texture; not measured
ancient basalt. Other surfaces are original physically shaded
lime plaster/brick/terracotta analogues. Complete surface finish
and architecture remain simplified.

Isolated mesh validation passes: 143,735 vertices / 249,916
triangles. 258 actual route ground probes, 257 consecutive eye-clearance
segments, north/west opening and flanking wall rays, and exact
hero-camera ground checks are predefined. Existing CP8 geometry
and all preceding tests remain enabled. No historic photograph
or photometric ground truth exists.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --ludus-context --compare-ludus --ludus-second-view --render \
 --view ludus-approach-context --out out/cp9 --width 640 --height 480 \
 --samples 8 --threads 1 --sun-elevation 32 --sun-azimuth -135 \
 --exposure -.65 --sun-energy 2.8 --world-strength .40
```

The hero view looks across the historical neighbourhood from the
interpreted southern road, with original Colosseum at left and
Ludus site toward the right. The baseline hides only actual new
Ludus objects, restoring the identical selected CP8 scene and
same camera/light/samples. A +2.12m eye-shift verifies real scene
geometry if the bounded third render completes. The model and
visual trial are unselected until actual validation.

## Actual matched and translated result — unselected

All three actual views completed on one CPU thread, 640×480, eight
raw samples: candidate 13.36s, exact CP8 baseline 11.05s, translated
candidate 12.30s, displayed peak 1133.87 MiB; zero mesh validation
corrections. No denoising. All 1,852 preceding actual checks remained
valid, plus 258/258 new route ground probes, of which 252 were
actual new road stone hits, 257/257 new eye-clearance segments, both
north and west gate opening rays and both corresponding wall flank
rays. Measured hero eye heights above actual ground are 1.644 and
1.654m. This is geometry validation, not an ancient grade measurement.

The scene establishes an approximately anchored Ludus exterior and
foreground individually modeled road surface where the baseline was
empty. The actual context camera points too far eastward to show the
Colosseum; most of it is outside the left edge. The mid-ground is a
broad empty earth intersection, and the Ludus frontage still looks
too flat, repetitive and simplified. The second actual translated
view confirms the new architecture and individual pavement are 3D
but does not resolve the visual defect. No context or photorealism
selection: CP9 remains on its optional experimental branch, CP8
main unchanged. A defensibly grounded connected plaza, visible
surface-scale architecture and an actual view which includes both
sites are prerequisites for selecting the urban context.

- [Actual matched and translated images](proof/cp9-candidate/comparison.jpg)
- [Original context pixels](proof/cp9-candidate/ludus-approach-context.png)
- [Original baseline pixels](proof/cp9-candidate/ludus-approach-context-cp8-baseline.png)
- [Original translated pixels](proof/cp9-candidate/ludus-approach-translated.png)
- [Physical audit](proof/cp9-candidate/physical-audit.json)
