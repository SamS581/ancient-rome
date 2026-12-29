# CP16 physical interior ashlar, transverse arches, and surface finish

Experimental on CP15 source-scaled arcade geometry. CP13 main remains
selected. CP15 was physically sound but showed very smooth pier masses.
This independent optional pass preserves CP15 bearing positions, existing
core solids, CP13 exterior/portal, CP11 context and previous floor.
No additional speculative city buildings or third-corridor daylight
shafts. The focus is physical articulation over broad visible surfaces.

## Primary architecture source and interpretation

[George Ledwell Taylor and Edward Cresy, *The Architectural Antiquities
of Rome*, II (1822), pp273–275, 295–296 and 323–324](https://commons.wikimedia.org/wiki/File:The_architectural_antiquities_of_Rome_(IA_gri_33125015059856).pdf).
Getty Research Institute public-domain scan, original SHA1
36adf19eca98ca5c731e70328c08330dab147be3 and SHA256
f1631fac677f6709c029431ea80cea314904891b6ebc83cc87cb1936b4b96b18.
Plate CXXIV, section through No.21 (PDF page 313), visibly depicts
the two outer arcades, horizontal spring-level moldings and successive
transverse arch strips. Retained [oriented page](proof/cp16-candidate/section-313.jpg)
and [lower-gallery detail](proof/cp16-candidate/section-313-crop.jpg).
Plate CXXV, section through No.46, PDF page320 provides another
architectural gallery/stair view (retained oriented plate).
The text describes travertine piers and arches, stone pilasters and
architraves at springing, and concrete/rubble vaults with thin stucco.
It also describes large regularly dressed stone blocks in lower orders
and some irregular bed joints. The two source sections are NOT exact
sections at our north entrance, and their band widths and stone bond
are not reliably measured from the scan. Our physical transverse vault
bands and modest impost profiles interpret these source facts; stone
joint heights, coursing and surface wear are illustrative, not precise
historical reconstructions. CP13 marble and stucco portal is retained.

Important future work: the original text at PDF pp323–324 identifies
circular perforations in the vault lighting the *third* corridor,
and borrowed light in stair landings. These can inform the rejected
CP14 darker inner route, but do not justify inventing new apertures
in this CP16 reconstruction. No fake lamps or fill lighting.

## Physical surface articulation

Retained original CP15 structural masses behind the new blocks. These
thin closed geometry shells articulate the visible surfaces of larger
travertine ashlar cores; the thin render mesh is not a historical
claim of masonry veneer. Actual depth 9–55mm with reconstructed
shallow arrises and physical backing behind narrow seams.

Across all eighty bays, the five annular-facing sides of three rings
receive 400 pier face treatments containing 8,792 large beveled blocks
and 400 pilaster faces with 3,200 stone blocks. Another 1,200 stepped
impost molding courses remain confined to solid piers (not across the
clear radial openings). 474 jamb return faces have 9,164 closed beveled
stones (the north axial aperture's source-specific cladding is
retained). 160 transverse vault bands, 2,720 individually closed
archvoussoir-like pieces, follow the existing two annular curved
soffits, with at most 107mm inward protrusion. The source-shaped
arch ribs are an interpretation, not an assertion that every historic
bay had precisely this form. The overall 300,224 vertices/495,048
triangles build preserves positive signed volumes and closed edges
for every new solid component in separate pure-Python tests.

## Material rights and realism

Uses existing, hash-verified [CP7 CC0 manifest](assets/cp7-materials.json)
with Rob Tuytel / Poly Haven
[white sandstone blocks 02](https://polyhaven.com/a/white_sandstone_blocks_02),
[CC0 license](https://polyhaven.com/license). Eight surviving color and
height maps checked SHA256 before use, cropped only within modern
stone interiors (no photo of Rome embedded). These photographed
modern sandstone microstructures are a generic **surface analogue**,
not proof of ancient Tivoli travertine lithology, color, finish or
wear; the travertine type itself is supported by original survey.
The scene combines a pale warm stone tint, maker-scale approximately
0.6m × 0.17–0.20m photographic repeats, little random tone variety
and restrained 4.5mm bump, not texture reprojection or baked shadows.
The curved vault uses subtle physically scaled lime stucco grain and
a matte material, not modern ruin damage or invented figural panels.
Source relief is geometry, not baked perspective. No music or other
restricted assets.

## Candidate gate

Exact CP15 raw same-camera A/B: hide independent masonry and restore
the old vault material for baseline. Same sky/sun, bounce count,
exposure, camera, resolution and samples. Retain every actual raw
un-denoised PNG; optional compositor denoised preview separately named,
no substitute for raw or evidence of added detail. The 640 support,
640 walking, 640 vault, radial and daylight-path tests from CP15
and all CP13 checks remain unchanged. Additionally verify ≥395/400
independently articulated pier surface hits, ≥465/474 jamb return hits,
and 160/160 physical transverse band overhead hits. These new rays
demonstrate actual geometry on the target surfaces and preservation
of clear corridor, not archaeology-grade geometry or a runtime.
No actual render or selection yet.

## First actual comparison, translated pending

The 640×480 raw candidate first actual finished in 61.97 seconds.
It uses exactly the archived CP15 and restored CP13 camera, exposure
+0.65, sun elevation28°/azimuth65°, energy2.8, sky .4, same max6/diffuse4
bounce settings and 8 samples. The archived raw CP15/CP13 at checkpoint
602512928f5076e28ed422ecb37dd70fb77d45dd are reused, not falsely
reported as newly rendered. The actual CP15 ring QA and CP13 north
portal QA objects are exactly identical to their earlier audits.
Camera list and all render settings except elapsed runtime match.
See baseline-reuse-audit.json for raw SHA256 values and explicit
reproduction check. No denoised approximation; only raw actuals.

All newly predeclared tests succeeded exactly: 400/400 articulated pier
hits, 474/474 return hits and 160/160 transverse band hits. All prior
640/640 support, 640/640 clearance, 640/640 overhead vault and 160/160
unobstructed daylight-path rays likewise passed (all values identical).
Zero mesh validation corrections. The way the curved vault bands
articulate the actual curved ceiling and the larger visible wall blocks
now have clear joints is a meaningful localized spatial and architectural
improvement. The raw image remains extremely noisy and the scene is
still simplified and empty. The translated raw was interrupted at
sample 5/8 by the 150s total cap and no translated image exists yet.
Keep this on experimental branch until that actual independent view
is complete and visually reviewed. No interaction or photoreal claim.

## Translated actual and optional selection

The second separately bounded one-thread render completed exit0
in 59.75s. Its camera is translated 2.418m from the matched CP16
walking station, physically at 1.651m actual ground clearance.
All CP16 masonry, CP15 annular, CP13 north-portal, CP11 context,
CP8 paving and earlier context QA objects compare exactly between
the two independently built scenes. Same 8 raw samples, 640×480,
light transport, sun, exposure, and sky. Both images are raw
un-denoised actuals. The translated actual shows the stone courses
and curved ribbed vault consistently, as well as the still empty
unreconstructed context beyond the outer opening. This is a
localized physical architecture improvement, not photorealism
or an interactive runtime.

Promote the combined source-scaled CP15 ring foundation and CP16
articulation as **optional flags together**. The weaker CP15-only
render did not previously merit visual selection, and CP14 dark
deep passage is not included or depended on. CP13 remains the
default without the new flags. No change to earlier optional
configurations, and no claim of exact ancient block bond,
all-around historical accuracy, or finished city.
