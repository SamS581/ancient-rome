# CP6 candidate — source-aligned Baths of Titus approach and city context

The selected CP5 amphitheatre and CP3 Meta Sudans context remain unchanged.
CP6 adds an explicitly approximate Flavian urban backdrop beyond the
northeast promenade. It is intended to test a visually coherent
human-scale route and elevated architecture, not to claim a completed
or measured Baths of Titus reconstruction.

## Atlas evidence and date gate

Rights-cleared public-domain-marked Rodolfo Lanciani (1845–1929) *Forma
Urbis Romae* historical atlas sheets
[29](https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Tavola_29.jpg)
and [30](https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Tavola_30.jpg)
were accessed as bounded 3840-pixel previews. The scans derive from a later
reprint of the 1901 atlas. Only map-derived coordinates/registration
parameters and source hashes are stored in the repository, not the raster.

`context_sheet_align.py` verifies the exact three input hashes, performs
a similarity fit of the earlier 1643×972 CP3 crop against sheet 29 using
1,700 preselected contrast features, and evaluates the other 1,700 features.
Independent reserved image contrast correlation is 0.93428 and mean
absolute normalized contrast residual is 0.03541. Adjacent mapped borders
were fitted and the sheet 30 left edge attached to sheet 29's right edge
by a similarity transform. The reconstructed eastern amphitheatre ink
outline is mostly black, unlike the surviving western blue circle; the
initial incorrect blue-annotation trace was rejected. Independent manually
traced black perimeter points (selected before the fitted overlay) yield
0.489 m median and 2.499 m maximum **nominal ideal-ellipse shape
residual**, with the scale inherited from CP3. These figures describe
cartographic agreement only, not geographic survey accuracy, the real
elliptic footprint, or first-century elevations.

Map 30 shows `THERM[A]E TITI` and its broad south-facing staircase
and terraced area. Source pick coordinates and approximate local positions:
the stair base (74.05,109.69 m), top (57.54,153.24 m), front terrace corner
pair about 121.6 m apart and approximate rear extent ~101 m inland. These
are plan anchors with both traced remains and speculative historical
layout; do not treat dashed inferred lines as an archaeological scan.

Primary historical evidence and limits:

- [Capitoline archaeological authority](https://www.sovraintendenzaroma.it/node/2316)
  dates the complex's dedication to 80 CE and locates it northeast of
  the Colosseum on the Oppian slope. The source reports excavated
  substantial walls and reliance on Palladio's historical drawings.
- [Stanford Digital Forma Urbis Romae project](https://formaurbis.stanford.edu/fragment_110.html)
  identifies a possible (not certain) fragment attribution and describes
  the monumental stairs faced by a vaulted portico, an elevated terrace
  with a likely garden occupying the front half, and the bath building
  proper in the rear half. It explicitly qualifies Palladio's plan
  and fragment positions as uncertain.
- [Platner & Ashby, 1929](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Thermae_Titi.html)
  give an approximately 105 × 120 m area and approximately 18 m rise
  above the amphitheatre paving. CP6 uses a nominal 120 × 105 m
  massing envelope, 18 m rise and map-oriented ~46.56 m combined stair run.
- The atlas includes later Baths of Trajan, Hadrianic Temple of Venus and
  Roma, Constantinian arch, and an incorrect pre-discovery Ludus Magnus
  location. **None** is added. [Capitoline municipal documentation](https://sovraintendenzaroma.it/sites/default/files/storage/original/application/b920da476b0f228407f99baac1931d27.pdf#page=3)
  identifies surviving Ludus Magnus geometry as second-phase Trajanic;
  the Domitianic school cannot be inferred by reproducing that later ruin.

## Geometry and appearance

The candidate is a bounded exterior only. It includes physically solid
side terrace foundations, two stepped flights (106 inferred steps) and
an actual landing, closed retaining volumes, a source-supported vaulted
portico concept interpreted as side colonnades, a partly planted front
garden and broad three-volume bath massing in the rear. There is no
represented precise ancient interior, bath ritual, named decorative
scene, authentic column count or unverifiable historical person.

An inferred surrounding slope rises toward the terrace from the reported
level difference and the map's visible contours; it is not a historical
DEM or survey. The approach road has 651 beveled physical paving cells
and an explicitly inferred walkway from the established amphitheatre
terrace. No exact original street route, choice of stone or surveyed
collision navigation is established. The existing Colosseum and fountain
geometry are kept unchanged.

The stone surfaces retain the proven generic CC0 textures and procedural
physical materials from CP2/3. The new bath masonry is a source-plausible
illustration, not measured Baths-specific exterior material. [Middleton's
1888 archaeological survey](https://upload.wikimedia.org/wikipedia/commons/3/34/Ancient_Rome_in_1888_%28IA_ancientromein18800midd%29.pdf#page=163)
describes regular Flavian triangular brick facing, and
[Meiggs's archaeological Ostia observations](https://www.ostia-antica.org/fulltext/meiggs/meiggs-1973-6.pdf#page=62)
report thin early imperial / Flavian brick proportions. These support the
illustrative metric thin brick pattern in the visible retaining structure,
not exact brick type or dimensions of the Baths of Titus. Pale plaster,
tile-like roof ridges, garden soil, wooded stems and broadleaf blade colors
are original procedural analogs; no specific plant species, roof pattern or
pale plaster hue is asserted. The 8 inferred garden trees have real
volumetric branch meshes and individually oriented modeled leaf blades
rather than camera-facing trees or pasted real photographs.

## Candidate verification and benchmark

`bath_context.py` generates and independently checks finite vertices,
indices, approximate 120 m frontage and 105 m literature depth, 18 m
vertical rise, ~46.56 m mapped run and 106 steps. The isolated candidate
has approximately 74k vertices/57k triangles, including real plant blades,
separate supporting portico geometry and actual approach stone pavers.
Actual Blender rays for the proposed route floor, stairs, landings and
eye-height clearance are predeclared. No interactive walk or exact
historic grade is claimed.

`--baths-context` adds these objects to the selected CP5 scene.
`--compare-baths` renders an actual second baseline after hiding only the
new bath context objects. Both frames have identical camera, CP5 geometry,
exposure/sky/sun and samples. The tests are predeclared; no historical
photometric ground truth exists. Two new virtual walking-height
viewpoints are `baths-approach-context` and `baths-stair-foot`.
The first is a context composition and the second looks toward the
physical access stairs. The current Blender reset lacks OIDN; preserve
raw images and explicitly note low-sample noise.

Candidate bounded command:
```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
  -P render_scene.py -- --variant cp5 --context --baths-context \
  --compare-baths --render --view baths-approach-context --out out/cp6 \
  --width 640 --height 480 --samples 8 --threads 1 \
  --sun-elevation 32 --sun-azimuth -105 --exposure -.65 \
  --sun-energy 2.8 --world-strength .31
```

## Actual result — unselected context candidate

The matched context/baseline pair completed from the same 640 × 480 virtual
walking-height pose, eight samples, one CPU thread, no denoising, and
exactly equal camera, light, exposure and existing architecture. Candidate
23.78 s / baseline 14.95 s, displayed Cycles peak 1024.87 MiB.
All 51 mesh batches required zero validation corrections. All 1,099
previous facade/context checks remain valid. A first automatic report
misclassified the lowest 0.17 m step with a 0.20 m threshold; independent
probe specifications show 119 stair/landing/top points when classified
above 0.10 m (above all 0.065 m approach probes). The corrected classification
retains all actual physical tests: 250/250 ground rays, 249/249 eye-height
segments, 119/119 stair/landing/top hits.

The actual frame establishes the mapped hill/terrace and portico context
where the CP5 baseline had empty flat space. Nevertheless, the two large
smooth sloping faces look artificial, the rear bath and garden are mostly
occluded, and the low-sample noise and sparse foreground are conspicuous.
This is insufficient as a visual realism improvement: CP6 is **unselected**
and available on its explicit optional research branch. CP5 main remains
selected unchanged. A substantially improved terrain/retaining structure
and another actual eye-height approach view are prerequisites to selection.
No historical topographic survey, measured material appearance,
photometric reconstruction or engine navigation is asserted.
