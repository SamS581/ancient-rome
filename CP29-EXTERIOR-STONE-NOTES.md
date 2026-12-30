# CP29 — bounded exterior travertine finishing contrast (candidate)

## Source / chronological distinction

The *Art of Making in Antiquity* project (King's College London)
documents actual historic architectural tool marks in the Colosseum.
The record [PR203_01_13](https://aofm-os.kdl.kcl.ac.uk/explore/sources/415/)
identifies rough point chiselling on three lower pier blocks and more
careful work on the bracket above. [PR203_01_14](https://artofmaking.ac.uk/explore/sources/416/PR203_01_14)
records a smoother carved capital compared to the column, and explains
that conspicuous clamp holes are later removal damage. The
[tool research](https://artofmaking.ac.uk/content/essays/2-stoneworking-tools-and-toolmarks-w-wootton-b-russell-p-rockwell/)
describes actual hand-tool finish methods. Search-index record descriptions
were accessible but direct pages returned errors; no source photo was
downloaded or embedded. The separate
[Oxford Corsi Tivoli travertine catalogue](https://www.oum.ox.ac.uk/corsi/catalogue/classi)
entry 14 explains its chemical-precipitate origin, characteristic pores
from organic inclusions and compact vs porous variation; the archive
and research identify travertine on the amphitheatre. The current
exterior has two millennia of damage, repairs and spoliation. This is
a broadly late-Flavian appearance hypothesis, not a copy of today's
pockmarked ruin, and **no clamp-extraction holes or later crusts
were added**. The original placement/frequency and dimensions of the
toolmarks and exact ancient stone albedo are not measured.

## Physically scaled material variation

- Exact inherited physical CP5 exterior geometry throughout; no extra
  building mass, displacement or new geometry. Distinguish all seven
  ashlar batches (roughness .67–.85, maximum pore bump 6.5mm) from seven
  curved-shaft batches (.57–.77, 2.8mm) and carved moulding batch
  (.50–.69, 1.8mm). These are physically motivated but illustrative
  shader parameters, not archaeological measurements.
- Retain the existing verified CC0 ambientCG Travertine001/005
  procedural material bundles from CP2, maker-stated extent 1.2m.
  Their low-frequency variation, natural-style pores and roughness
  are material analogues not photographic measurements of Roman
  travertine. Mix only muted grayscale mineral variation, never
  baked modern damage. Use existing CC0 Poly Haven white sandstone
  photo-derived dressed0–3 physical-scale crop samples from CP7
  solely as a modern analogue for fine dressed mineral grain.
  Their different lithology is explicit. Exact existing source hashes,
  stated dimensions and CC0 licenses in assets/materials.json and
  assets/cp7-materials.json. No new external texture downloads.
- Original deterministic 1.2m × 1.2m 1536px toolmark 16-bit height
  texture from 1,800 short irregular depressions. Periodic wrap.
  Inferred 4–12mm length/1.8–4.4mm width, bounded 2.5mm material
  bump scale in rougher groups; no claim of physically scanned
  ancient mark sizes. Rough block group ids 1,4,6 are arbitrary
  deterministic variation within existing component batches, not
  mapped precise surviving marks. The smoother shaft/moulding
  sets use much weaker relief. Mild warm-neutral mineral soiling
  near ground below 0.88m, no post-Roman ruin effects. All colors
  and roughness parameters are interpretive.
- Actual shader assignment and linked Base Color/Roughness/Normal
  gate for expected 15 original material batches, no displacement;
  all original ray/geometry gates unchanged. Nine new ground
  support rays over 2m walking-path translation from archived CP5
  observer position; preserve exact baseline eye height and view
  pose. No continuous runtime navigation claim.

## Predeclared actual comparison

Reuse exact prior CP5 selected archive [raw PNG](proof/cp5/stone-terrace-detail.png)
and [physical audit](proof/cp5/physical-audit.json) for initial 640×480
8 sample raw comparison (no filter, no camera/exposure/lighting
changes). Prior scene uses only --variant cp5 --context. If baseline
physical settings/mesh counts differ, do not label a matched result.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --exterior-finish \
 --render --view stone-terrace-detail --out out/cp29 \
 --width 640 --height 480 --samples 8 --threads 1 \
 --sun-elevation 32 --sun-azimuth -105 --exposure -.65 \
 --sun-energy 2.8 --world-strength .31
```

Only if the raw paired visual demonstrates a meaningful physically
credible broad finish contrast, independently render the predeclared
`stone-terrace-finish-translated` view at same settings. No matched
translated old baseline exists; persistence only. Do not compare
processed against raw as material effect. If separate OIDN test,
both sides require exact same renderer settings and valid HDR input.
Open sky can exceed OIDN albedo guide range; no clamp or false
guide success (see CP28). Candidate actual results below.

## Actual result — experimental, not selected
Actual raw candidate completed 36.70s, archived CP5 raw baseline 36.31s, peak 1,007MB. Exact camera/light/exposure/sample maximum, original source 4/2 transport settings, all material-index mesh statistics/counts equal, all 480 existing exterior rays and 15 actual shader-material mappings passed, plus 9 actual support hits along the 2.15m translated camera path with ~1.65m eye clearance (not a rendered translated image or continuous runtime navigation). The direct actual 8max raw comparison looks only slightly cooler and less yellow; it is not convincingly richer or more lifelike. The finite-sample noise obscures subtle physical bump effects. Do not claim exact stone measurements, photo accuracy or recovered historic material detail. Preserve prior CP28 selected main without this candidate, no translated render claimed.
