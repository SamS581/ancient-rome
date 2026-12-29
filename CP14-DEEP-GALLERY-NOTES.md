# CP14 source-depth guided radial gallery extension

Independent optional candidate on selected CP13. This tests consequential
spatial transition rather than another small ornament or speculative
neighborhood facade. The existing north portal measured-ratio study,
physical cladding and CP11 route remain without alteration. The older
generic full-height seating-support proxy obstructed this entrance beyond
roughly eleven metres. Its four central original segments are separately
partitioned, with exact oriented face tuples preserved for A/B.
The candidate retains their upper support region, adds a physical
ground-level splice arch, and extends the route into a source-informed
sequence of three further arches and short portion of third annular corridor.

## Original surveyed source

[George Ledwell Taylor and Edward Cresy, *The Architectural Antiquities
of Rome*, volume II, London 1822](https://commons.wikimedia.org/wiki/File:The_architectural_antiquities_of_Rome_(IA_gri_33125015059856).pdf),
Getty Research Institute, public-domain-marked scan of the original edition.
Downloaded exact file (SHA-1 independently verified
36adf19eca98ca5c731e70328c08330dab147be3; SHA-256
f1631fac677f6709c029431ea80cea314904891b6ebc83cc87cb1936b4b96b18).
Original plate CXVI on PDF pages 270 and271 was visually inspected at
2.8 px/PDF point and source-relative pier picks are saved in
[plan-anchor.json](proof/cp14-candidate/plan-anchor.json) and
[public-domain annotated source crop](proof/cp14-candidate/plan-picks.jpg).
The two source halves are separately scaled using the authors' reported
transverse building diameter 513 ft 5 in (156.4894m). Picking near the
fold at the closest piers, the interpreted row fronts are approx 7.74m,
14.00m, 19.58m, 23.94m, 28.55m and 34.20m inward from the original outer
wall. Both sides of the fold agree approximately, but this is a
nineteenth-century plan scale reading of the near-axis piers, not
geodetic survey accuracy and not directly measured 95 CE facades.
The last four offsets guide the new intermediate supports and annulus.

The original text on PDF pages 273–275 describes the deliberately wider
north opening (16 ft 4 in vs normal 14 ft 6 in, corroborating CP13's
independent antiquarian relative width though measurements differ),
the five concentric corridors, original substantial travertine floors,
travertine piers and pilasters with architrave spring, rubble/cement
vaults originally covered with thin stucco, and the rising pavement
between the second and third corridors. The extra decorations at north
entrance and arches 38 and 39 are also described. This is independently
consistent with the Colosseum Archaeological Park's excavation evidence
for the original floors and north stucco finish, cited at CP13.
Plate CXXIV/CXXV sections were inspected, but depict other wedges rather
than this exact north axial route. Do not copy their stairs into a
privileged north entrance without support.

[Soane Museum Codex Coner section SM 115/40](https://collections.soane.org/ARC14526)
and catalogue scholarly discussion distinguish the two outer annular
corridors, three linking arches and the higher third annular gallery,
followed by further inner corridors. The catalogue corrects older
conjecture: the intermediary arches have similar crowns but the middle
arch is narrower and stilted. These distinctions are interpreted in the
new three physical arch apertures at the source-relative positions.
No protected Soane scan is embedded or transformed.

[Beste and Rea, 2022, Römische Mitteilungen, 128:336–358,
DOI 10.34780/izc6-l6zf](https://publications.dainst.org/journals/rm/article/view/4033)
provides recent archaeological identification of the fourth/fifth
corridors, marble in elite zones and approx one-metre grade difference
between IV and V. This confirms that the Colosseum's inner routes were
not flat, but does not measure the second-to-third slope in this pilot.
The candidate chooses an explicitly inferred 0.90m rise; no survey
claim. It does not reconstruct inner podium, later interventions,
arena or full imperial box route.

The primary plan also exposes a prior weakness: the current CP13
simplified ring offsets 5.8m and 10.3m are **too compressed** compared
with the relative plan trace (~7.7m and 14m). They remain at the prior
selected offsets to preserve the existing outer structure in this
localized extension. The physical splice is therefore explicitly a
temporary connection, **not a historically accurate extra arch**.
Later reconstruction must realign both outer ring depths globally;
this cannot be silently corrected only at one bay without affecting
upper support geometry. The new three pier depths and the third
gallery are source-positioned approximate geometry, not a new
survey of this ancient entrance's exact depth/width/height or decoration.

## Candidate and actual tests

Isolated 3,696 vertices / 5,792 triangles: 124 solid sloped floor slabs
(0.45m inferred construction thickness based on CP13 archaeology),
three source-positioned arches with narrower center and equal approximate
crowns, one provisional splice arch, six inferred side recesses,
ten original/source-plausible plaster panels, barrel shell and short
physical third annular gallery. Existing CP13 blocks, original color
and outer column geometry retained. A separate no-Blender source
partition test confirms all 1,440 original backing oriented face tuples
exactly unchanged when aggregating its four separated segments.

318 predeclared real floor rays, 315 radial walking-eye segment tests,
three further arch opening checks, six solid jamb checks, three overhead
vault hits, three eye-height checks and all earlier physical probes.
The independent actual candidate and restored CP13 matched baseline
are both evaluated at the same interior-adapted exposure, same sun,
sky and physically greater diffuse bounce count for indirect daylight.
This is camera adaptation, not a fabricated archaeological radiance
measurement. No artificial fill or lamps added. If the deeper route
remains visually black, do not promote merely because geometry passes.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving --gatti-context \
 --north-portal --deep-gallery --deep-light-transport --compare-deep \
 --render --view north-deep-approach --out out/cp14 --width 640 --height 480 \
 --samples 8 --threads 1 --sun-elevation 28 --sun-azimuth 65 \
 --exposure 1.2 --sun-energy 2.8 --world-strength .40
```

An additional translated view can be rendered separately at
north-deep-translated with identical settings (or by
`--deep-second-view` if within bounded render cap). The further actual
north-deep-inside camera is inside the new candidate extension, not
a matched CP13 comparison because CP13 had a solid wall there.
No rendering or quality selection has occurred yet.

## First actual support test failed; physical correction before retry

Actual Blender construction reached the new floor test but only
223/318 rays met the original floor-elevation tolerance (221 hit
new surfaces). The run stopped at that assertion; **no image was
rendered and the renderer was immediately released**. The expected
cause is the regular longitudinal center joint between the four
physical slab rows: without a continuous bedding surface, center
probes fell through gaps in the extension. The source excavation
report establishes actual lime/pozzolana support preparation.

The candidate now includes 31 physically closed continuous sloped
bedding cells under the entire gallery slab extent, at the actual
block bases, plus 123 thin inferred lime/grit joint-fill strips across
slab seams, with level-following top 0.012m below the slabs. The structural
bed itself is below the 0.45m blocks and is not exposed; only the
proposed shallow joints close gaps. The original floor-support count and 0.035m
height tolerance are unchanged: **all 318 rays must still hit physical
support**. Distinct predeclared new surface count >=304, actual slab
count >=200 and actual shallow seam-fill count >=80 reflect the
three test lines (one straight longitudinal seam, two slab interiors).
This is a physical missing-piece correction, not a relaxed pass
threshold. Actual validation remains pending.

## Corrected physical audit and visual decision

The original Blender test rejected 95 unsupported center-line floor
samples (223/318 supported, 221 stone). The revised physical construction
contains 31 continuous lime/pozzolana bedding cells below the 124 stone
slabs and 123 narrow, recessed probable joint-fill strips, without
loosening any floor tolerance. This gives 4,928 vertices and 7,640
triangles for the independent addition. The corrected real scene supports
all 318 floor samples (221 stone, 97 joint material), all 315 radial
walking-height segment checks, with measured local segment grade range
1.984–5.706 percent and inferred continuous design slope 3.872 percent.
The predeclared arch, jamb, overhead and eye-height tests all passed.

Both raw matched 640×480 Cycles images used 8 samples, no denoising,
identical camera, exposure +1.2, sun elevation 28 degrees / azimuth 65,
sun energy 2.8, world strength 0.4, max6/diffuse4 bounce counts; candidate
49.13s and restored CP13 comparison 43.93s, peak scene allocation
approximately 1,149.55 MiB. The 150s wall-clock cap stopped the third
translated image at sample 1/8; no translated image exists and no
translated appearance claim is made. The near opening now reveals
physical depth where CP13's proxy wall was blind, but the deeper scene
is mostly black and visibly Monte Carlo noisy. The provisional splice
also appears conspicuously rectangular from this location. This is
**not selected**; retain CP13 on main until deeper lighting and the
entrance transition are convincingly reconstructed. No historical lamp
placement is asserted; natural indirect illumination and coherent
source-supported aperture geometry are the next research goals.
