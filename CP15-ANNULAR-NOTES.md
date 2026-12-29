# CP15 source-scaled outer annular corridors (experimental)

CP13 remains selected. CP14 was rejected as dark and schematic despite
physically sound deeper floor support. Rather than fabricate shafts or
bright historical lamps, this independent candidate reconstructs both
outer, naturally open annular corridors at a more defensible source
scale. The previous simplified bearing rings are too close together.
This optional alternate geometry is directly based on CP13, retains
the exact exterior, CP11 street and CP13 north aperture when enabled,
and does not require CP14 or its provisional deeper splice.

## Evidence and historical limits

[George Ledwell Taylor and Edward Cresy, *The Architectural Antiquities
of Rome*, volume II, London 1822](https://commons.wikimedia.org/wiki/File:The_architectural_antiquities_of_Rome_(IA_gri_33125015059856).pdf):
Getty Research Institute public-domain edition, exact supplied original
SHA1 36adf19eca98ca5c731e70328c08330dab147be3 and SHA256
f1631fac677f6709c029431ea80cea314904891b6ebc83cc87cb1936b4b96b18 verified.
Original ground plan plate CXVI (PDF pp270–271) was traced near the
northern axis from both scan halves, using the stated transverse
diameter 513ft 5in. Retained source and scale readings:
[annotated public-domain plan](proof/cp15-candidate/plan-picks.jpg),
[plan trace data](proof/cp15-candidate/plan-anchor.json).
First two successive interior radial fronts ~7.735m and ~13.998m,
rather than prior proxy 5.8m and 10.3m. The two halves differ slightly;
these are source-relative readings from an early nineteenth-century
measured drawing, not modern geodetic precision or direct late-Flavian
survey. Applying a common offset all around our approximate ellipse,
including all stories, is explicitly inferred; the plan alone does
not prove constant thickness or radial arc width, nor exact upper-level
alignment. The actual radial walls converge to multiple centers, not
a simple global ellipse. This is a spatial correction, not archaeology-
grade as-built measurement.

The source text (PDF pp273–275) describes five annular passages, outer
two open arches and travertine piers and floors, pilasters carrying
architraves supporting cement/rubble vaults covered originally by thin
stucco. It describes the first Ionic level over the two outer passages
and stair access between second/third corridors. Thus improved natural
lateral light is a source-compatible physical test; no false daylight
apertures or artificial lights. Historic sky state and camera exposure
are illustrative. A bounded rear support wall at ~18.748m is a
temporary pilot edge, not a source claim of a solid third gallery.
No internal stairs, arena, central imperial route or final city yet.

## Physical model and test gates

The replacement uses 480 existing-style inner arches over three
levels and six annular barrel vaults, relocated together to maintain
bearing alignment. Resulting clear *modeled* radial widths 5.035m and
4.312m use inferred 1.95m pier thickness. The two first-order gallery
faces gain 400 physically solid, modest pilaster/foot/impost profiles
in travertine. This is an explicitly simplified interpretation of
source-reported pilasters, not a reconstruction of exact profile or
continuous architrave (which could obstruct the radial arcades if
misinterpreted). Another 240 thick beveled flooring blocks connect
the hero's original CP13 seven-bay floor to the bounded rear floor,
without overwriting previous slabs. Source-supported initial CP13
marble/plaster northern inner facing modules are relocated with their
arches, preserving the original portal and floor.

Pure Python independently compared every oriented original CP13 portal
face against the aggregation of its exact original split batches, and
verified the two radial configurations consume identical seeded RNG
state. Each contains 257,280 vertices and 386,560 triangles;
the added stone profiles and floor have 15,680 vertices / 24,000 tris.
The original source and geometry audit is archived. Exact old radial
geometry is retained in separated original batches; CP13 fallback
restores them and hides all independent changes. Without the flag,
the CP13 source configuration remains unchanged.

Predeclared actual Blender checks include both full corridor
centerlines: 640 floor support rays, 640 unobstructed eye-height
segments, 640 overhead vault hits, 80 outside-to-inner radial openings,
80 internal clear rays, 80 pier hit rays, 160 radial unobstructed
daylight paths, three 1.65m eye-height support checks and all previous
physical QA. Existing upper-backing ray endpoint extends beyond the
new explicit bounded rear wall so that the same obstruction check is
performed at the physically changed depth. No actual results claimed
yet. Match candidate and CP13 under the exact same camera, sun,
exposure, sky and bounce configuration. Test true 2.4m translated
near corridor view before selection. Raw sampling noise and unobserved
historical detail must remain explicit.

## Actual matched results: geometry passes, visual quality not selected

Both actual 640×480 Cycles images completed exit 0 (candidate 57.00s;
baseline 59.95s, peak reported scene memory 1185.77 MiB). They share
exact 8 samples, raw/un-denoised output, eye-height camera and field of
view, exposure +0.65, sun elevation 28° and azimuth 65°, sun energy 2.8,
sky strength .4 and max6/diffuse4 light bounces. The original CP13
configuration was restored by hiding the independent candidate batches
and restoring the original isolated batches; the same camera/settings
were verified exactly from the output metadata.

All predeclared physical checks passed: 640/640 actual floor-support
rays, 640/640 annular walking segments clear, 640/640 overhead vault
hits, 80/80 fully exterior-connected radial openings, 80/80 inner
radial openings, 80/80 pier hits and 160/160 direct radial daylight
paths. Actual camera eye heights 1.6478, 1.6510 and 1.6500m. Previous
CP13 48/48 floor rays (45 stone) and 165 radial clear segments still
passed; mesh validation corrected zero objects. These rays validate
physical accessible geometry, not an interactive runtime or ancient
survey.

The candidate visibly opens the lateral gallery compared to the prior
compressed geometry, with plausible oblique natural sun and deeper
space. But both renders are noisy and the massive smooth piers, blank
walls and floor/ceiling finish still look schematic. The stronger
archival spatial foundation is worth keeping for masonry/lighting
research; this is not enough visual advance to select as the default
or claim lifelike realism. The 2.418m old/new camera pair for a further
translated candidate is prepared and its eye support validated, but
the translated actual was not attempted after rejecting the matched
visual result. CP13 main remains selected. Next refine broad existing
arcade surface detail, lighting contrast and actual masonry rather
than another bare massing addition.
