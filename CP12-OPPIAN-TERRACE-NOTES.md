# CP12 exploratory Oppian terrace context

This independent optional context starts directly from selected CP11.
It does not import the rejected CP6 or Ludus code. It targets the broad
blank horizon behind CP11's archaeology-grounded road, not the smaller
paving texture comparison. The date is late-Flavian ca. 95–96 CE.

## Source and uncertainty

- [Rome's archaeological authority](https://www.sovraintendenzaroma.it/node/2316)
  dates the Baths of Titus to 80 CE and locates them northeast of the
  amphitheatre, on the Oppian slope. Excavation established substantial
  parts of walls and at least three chronological phases. Only the original
  Flavian interpretation is attempted; later Hadrianic and third-century
  fabric, Baths of Trajan and Hadrianic temple are not included.
- [Stanford Digital Forma Urbis project, fragment 110](https://formaurbis.stanford.edu/fragment_110.html)
  provides provisional scholarly evidence of the baths plan, explaining the
  monumental staircase, vaulted portico, elevated terrace, probable garden
  in front and bath volumes to the rear. The fragment identification and
  Palladio's historical drawn plan remain disputed.
- Public-domain-marked Lanciani 1893–1901 atlas
  [sheet 29](https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Tavola_29.jpg)
  and [sheet 30](https://commons.wikimedia.org/wiki/File:Rodolfo_Lanciani_-_Forma_Urbis_Romae_-_Tavola_30.jpg)
  give the approximate local plan orientation, foot/top stair points
  and terrace anchors, recovered in CP6's source-only registration.
  Reserved ideal-ellipse plan shape distance was median 0.489m and
  maximum 2.499m, **not** a geodetic or archaeological survey.
  Derived anchor data are reproducible in oppian-anchor.json.
- Historical Platner/Ashby (1929) approximate 18m rise and 105 x 120m
  dimensions: https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Thermae_Titi.html .
  These are approximate literature dimensions, not direct measured levels.

Earlier attempts suffered an overly smooth artificial hill and huge
blank retaining surfaces. Here the lower and upper stepped retaining
wings have physically recessed vault/arch fronts, actual stair noses,
stone cornices and parapets, a restrained compact rear bath volume,
pitched roofs and eight volumetric clustered broadleaf trees on the
probable garden platform. **None** of the exact superstructure,
arch openings, tree positions/species, individual stair counts,
fenestration, roofing, color or finish is excavated. The west wing
steps back to avoid asserting an overlap between the CP11 original
excavated Gatti portico and the retrospective terrace plan. Their
relationship, exact ancient grades and precise front shape are unknown.
This is a hypothesis designed to contextualize the supported road;
do not call it an accurate full Baths reconstruction.

The material construction reuses CP11/CP8 rights-verified generic
CC0 stone maps and original physical brick/plaster/tile/plant shader
analogues. No copyrighted archaeological photographs, modern structures,
or downloaded unlicensed image are embedded. A separate optional
`--oppian-earth` original multiscale dry mineral material trial may
be evaluated independently, but the first geometry matched test leaves
it disabled to isolate the scene-context change.

## Validation and planned matched test

Isolated finite/index check: 52,338 vertices, 43,534 triangles;
106 inferred treads, 36 physical recessed arch bays, 8,280 individual
modeled leaf blades, 8 generic trees, 3 nominal rear mass volumes,
121 inferred stair-foot paving volumes. 108 actual support and 108
eye-height clear rays predeclared. All earlier CP11/CP8 checks remain
active. No actual rendered visual improvement yet and no selection.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving --gatti-context \
 --oppian-context --compare-oppian --oppian-second-view --render \
 --view gatti-road-portico --out out/cp12 --width 640 --height 480 \
 --samples 12 --threads 1 --sun-elevation 37 --sun-azimuth -25 \
 --exposure -.65 --sun-energy 2.8 --world-strength .40
```

The CP11 view, translated view and same daylight are fixed. Selection
requires actual visible scene-wide improvement, not just higher object
count or successful physical rays. If incomplete or too generic, retain
CP11 as selected without CP12. No exact historical photograph exists
to validate image pixel accuracy.

## Actual result: unselected

All three original 640×480 12-sample raw one-thread Cycles images completed
in the bounded run. Candidate 31.26s, baseline 25.04s, translated 25.92s;
reported peak 1147.59 MiB, zero mesh corrections. All 108 stair ground
and 108 eye clearance rays and prior physical tests passed. Candidate and
baseline had identical camera, sun, exposure, samples, and material
settings apart from the newly introduced geometry. The replacement
CP11 baseline has **exactly the same RGB pixels** as the previously
selected CP11 actual (zero per-channel error). No alternative earth
treatment was enabled.

The candidate fills much of the blank horizon, with a real physical stair
and two stepped wings; the translated +2.59m actual confirms spatial
continuity. However the arches and large wings are too repetitive and
schematic, and their exact first-century facade is not known. The upper
garden foliage and bath volumes are tiny and lack detail; the foreground
remains very incomplete and the low-sample noise is substantial. The
localized CP11 roadway remains selected, and CP12's **conjectural
surrounding architecture is preserved only on the experimental branch**.
Do not confuse more complete scene coverage with lifelike quality.

- [Raw matched and translated comparison](proof/cp12-candidate/comparison.jpg)
- [Actual physical audit](proof/cp12-candidate/physical-audit.json)
- [Exact matched baseline parameters](proof/cp12-candidate/oppian-baseline-audit.json)
- [Decision and raw hashes](proof/cp12-candidate/decision.json)
