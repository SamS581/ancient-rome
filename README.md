# Ancient Rome — Flavian Amphitheatre

**Checkpoint 5: verified source-informed local architectural geometry, with CP3 context retained.** Late Flavian Rome. The verified CP2 amphitheatre exterior remains a nominal ca. 84 CE illustration; the optional CP3 context uses an approximate ca. 95–96 CE convention, retaining the completed Flavian architecture. Neither is an authenticated view of a specific historic day. The project begins at the Colosseum and eventually expands toward the historic Forum as a minimal-interface, lifelike guided exploration.

![Matched actual CP3 and CP5 near-architecture render](proof/cp5/cp5-terrace-comparison.jpg)

![Matched actual CP2 and CP3 physical renders](proof/cp3/cp3-comparison.jpg)

![Earlier matched actual Blender Cycles comparison, CP1 left / CP2 right](proof/cp2/cp2-comparison.jpg)

![Actual CP1 Blender Cycles close exterior render](proof/east-approach.jpg)

These are actual offline physical renders, not reference photographs, UI mockups, or AI-generated concept images. CP2 replaces the empty third-order backgrounds with actual vaulted geometry and shading. The building still looks diagrammatic and **is not lifelike**. CP3 adds a source-dimensioned Meta Sudans fountain and physical, interpreted stone paving at the approximated historical-plan anchor. The fountain is too uniform and spare, and the low-sample renders are visibly noisy; its top, decorative details, water flow, exact grades and paving arrangement are uncertain. The paving, surface wear and ornament remain approximations, and most surrounding ancient city, statues, people, vegetation, awning and arena are not modeled. The matched wide view has low-sample noise and uses illustrative terrain outside the source-informed terrace. No real-time browser experience, authenticated 84 CE reconstruction, or improvement in close-range material fidelity is claimed.

## Run

Python 3.10+ and Blender 4.3+; no third-party Python packages or network are required.

```sh
python geometry.py --variant cp2
blender -b --factory-startup -t 1 --python-exit-code 1 -P render_scene.py -- --variant cp2 --render --view wide-context --out out/cp2 --width 640 --height 480 --samples 12 --threads 1 --exposure -.85 --sun-energy 2.8 --world-strength .40
```

Optional `--save-blend` creates a Blender scene for visual inspection and native Blender walk navigation; `--view north-east` or `--view close-portico` selects other defined but not yet rendered viewpoints. The tested second view used `--view wide-context --exposure -0.85 --sun-energy 2.8 --world-strength .40`. `--width`, `--height`, `--samples`, `--threads` control preview quality. Generated images and working Blend files are deliberately excluded from git except the small actual proof render and audit.

- `geometry.py` — deterministic metric architecture, masonry, paving, camera targets and tests, independent of Blender.
- `render_scene.py` — physical Blender scene with procedural materials, lighting, actual collision/visibility ray tests and output.
- `PROVENANCE.md` — evidence, uncertainty and reuse ledger.
- `proof/physical-audit.json` — raw audit from the actual build/render.
- `proof/east-approach.jpg` and `proof/wide-context.jpg` — compact copies of the two raw 640×480 un-denoised Cycles renders; no visual edits.
- `proof/east-approach.png` and `proof/wide-context.png` — original render pixels.
- `proof/physical-audit-wide.json` — actual second build audit with revised camera/exposure parameters.

## Verification (CP1)

Both independent builds generated 18 batched meshes, 526,352 vertices and 808,968 triangles, with zero Blender mesh validation corrections. There are 240 exterior arches, 40 attic windows and 6,374 terrace blocks. In both Blender builds, separate actual ray-cast tests passed all 80 exterior ground hits, all 80 unobstructed ground-floor arch openings and all 80 pier hits. Each raw one-thread 12-sample render took approximately 33 seconds; Cycles reported peak ~612 MiB. These are static visual and geometric tests, not an interactive-runtime performance claim. The wide shot retains considerable noise, overly uniform pale stone, incomplete third-tier occlusion and empty context.

## Verification (CP2 selected physical refinement)

The exact same wide camera and render settings as CP1 were retained: 640 ×
480, 12 samples, one CPU thread, no denoising, identical exposure, sky and
sun. The new 20 Blender batched meshes contain 943,312 vertices and
1,546,248 triangles, with **zero** mesh validation corrections. All 480
actual mesh ray checks passed: 80 terrace ground hits, 80 lower openings,
80 piers, 80 upper openings, 80 deeper upper-gallery backing hits, and 80
perimeter posts.

All seven fixed image patches predeclared from CP1's sky-filled third-order
openings are visibly shaded in the CP2 render. Mean encoded image luminance
falls from 0.794 to 0.166 (79.0%). This is a descriptive occlusion proxy
corroborated by actual geometry rays, not historic photo error or real-world
radiometry. The new interior ring and vaults improve solidity; the
ornamental relief and generic PBR stone do not yet have close-range
photographic or archaeological validation. Rendering took 46.76 seconds
and the displayed Cycles peak was 836.5 MiB on one CPU thread. No hardware
or interactive-performance claim.

- [CP2 notes, sources and limits](CP2-NOTES.md)
- [Actual raw CP2 PNG](proof/cp2/wide-context.png)
- [Actual physical audit](proof/cp2/physical-audit.json)
- [Matched fixed-region numerical comparison](proof/cp2/cp2-occlusion-comparison.json)
- [Earlier CP1 raw matched PNG](proof/wide-context.png)

## Checkpoint 3 — context foundation (selected optional scene)

Use the verified two-image low-sample matched context benchmark:

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P render_scene.py -- --variant cp2 --context --compare-context --render --view fountain-approach --out out/cp3 --width 640 --height 480 --samples 8 --threads 1 --exposure -.85 --sun-energy 2.8 --world-strength .40
```

This is a source-informed approximate late-Flavian fountain/intersection
illustration, not a completed reconstruction of the ancient city. The
optional CP3 context is chosen as an architectural massing and physical
material foundation. The CP2-only experience remains reproducible without
`--context`. A baseline render within the same scene hides exactly eight
new context objects, preserving the original camera, exposure, samples,
lighting and amphitheatre. No source photograph of the complete historic
fountain exists, so we do not report photometric accuracy.

The six closed fountain solids and 3,912 inferred physical pavers add
76,448 vertices and 137,232 triangles. All 480 CP2 rays still passed.
**286 new ground hits, 285 clear provisional route segments, 24 water
surface and 24 fountain body rays passed**; zero mesh repairs across 28
Blender batches. The 70.58 m provisional path is not a surveyed ancient
street and not yet an interactive route. Actual candidate/baseline
render times were 22.33/26.36 s at 640 × 480, eight samples, one CPU
thread, no denoising; the candidate's displayed Cycles peak was
881.78 MiB. Context uses a verified generic CC0 marble map, original
procedural basalt-like material and physical transmissive water.
The debated position and elevation of the Arch of Titus make it an
**unselected massing study only**, absent from the selected CP3 render.

- [CP3 evidence and chronology](CP3-CONTEXT-PREP.md)
- [Actual raw CP3 render](proof/cp3/fountain-approach.png)
- [Actual matched CP2 raw render](proof/cp3/fountain-approach-cp2-baseline.png)
- [Physical scene audit](proof/cp3/physical-audit.json)
- [Matched baseline audit](proof/cp3/matched-baseline-audit.json)
- [Raw comparison hashes](proof/cp3/cp3-comparison-audit.json)
- [Generic context marble source hashes](assets/context-materials.json)

## Checkpoint 5 — local architectural relief (selected geometry)

The earlier CP4 material-only near-view experiment was rejected as a
subtle and insufficient change; its
[actual raw comparison and experiment](https://github.com/SamS581/ancient-rome/commit/3987a25baad8defd0e9fdfa6946ed3f5da893d60)
remain available. CP5 instead uses a public-domain historical survey
and corroborating architectural descriptions to develop actual local
geometry: better-rounded and smoother curved shafts, three distinct
cornice profiles, two physical lower arch fascia bands and impost
profiles, first-order dentils, third-order square modillions and
restrained closed-backed ashlar seams. The simpler blocked-out second
and third-order capitals respect archival descriptions instead of
inventing finely carved versions. Local exact measurements and later
changes remain uncertain, and the established modern-source macro
envelope is unchanged.

Reproduce the selected CP5 near-view:

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 -P render_scene.py -- --variant cp5 --context --render --view stone-terrace-detail --out out/cp5 --width 640 --height 480 --samples 8 --threads 1 --sun-elevation 32 --sun-azimuth -105 --exposure -.65 --sun-energy 2.8 --world-strength .31
```

The exact previous CP3 near baseline was reused with verified camera,
sun, sky, exposure, sample count and resolution. The physical scene
validation kept all 1,099 facade/context rays valid with zero repairs
across 35 meshes. CP5 has 1,143,160 architecture vertices / 1,949,500
triangles and unchanged 76,448 context vertices / 137,232 triangles.
This is a physically meaningful near-facade improvement; there is
still visible raw-render noise, incompleteness, and a large gap to
lifelike quality. The upper forms require separate visual tests.
Render took 36.31 s, displayed Cycles peak 999.11 MiB (single CPU
thread). No photometric or interactive-performance claim.

- [CP5 historical measurements, geometry and caveats](CP5-RELIEF-SOURCE-NOTES.md)
- [Actual raw CP5 near-view](proof/cp5/stone-terrace-detail.png)
- [Matched earlier CP3 near-view baseline](proof/cp5/stone-terrace-detail-cp3.png)
- [Full physical scene audit](proof/cp5/physical-audit.json)
- [Exact matched comparison and raw hashes](proof/cp5/cp5-comparison-audit.json)

## Direction

Prioritize close eye-height views of physical stone, capitals, terrace
paving and representative upper-tier sculpture, using independent
rights-verified and historically qualified references. Develop the
geographically anchored surrounding late-Flavian urban context, then
test complete connected walking routes and physical lighting. Continue the ca. 95–96 CE contextual branch with phase-specific
urban massing only when the location and chronology are defensible.
Improve source-constrained fountain relief and terrace-level materials,
then validate additional translated walking views.

## Checkpoint 8 — optional physical terrace paving refinement

CP5 remains the reproducible base, with its existing geometry unchanged
unless `--cp8-paving` is supplied. The selected optional pavement
refinement uses a documented, inferred individual block layout with
6146 physical slabs, staggered and beveled at real dimensions, with
licensed proxy stone mineral maps. The archaeology supports the
travertine material, raised crepidoma and original surrounding terrace;
the exact slab pattern, joint widths, roughness and wear are not surveyed.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --compare-cp8 --cp8-second-view --render --view terrace-ground-pilot \
 --out out/cp8 --width 640 --height 480 --samples 8 --threads 1 \
 --sun-elevation 27 --sun-azimuth -112 --exposure -.65 \
 --sun-energy 2.8 --world-strength .32
```

All three actual raw views completed, with 672/672 further ground
and seam tests and 81/81 additional eye-height clearance segments;
all 1099 previous physical tests passed. The fixed walking-height
comparison verifies separate narrow edge shadows in the new blocks,
and the +2.186m translated view confirms physical 3D detail.
The source model remains schematic: prominent raw noise, pale and
overuniform materials, simple sky and incomplete ancient surroundings
are still far from lifelike. This optional component is selected as
a genuine localized physical improvement, not a complete scene or exact
historical ground appearance.

- [Evidence, provenance, raw tests](CP8-TERRACE-PAVING-NOTES.md)
- [Actual matched and translated views](proof/cp8-candidate/comparison.jpg)
- [Raw ground crops](proof/cp8-candidate/detail-comparison.jpg)
- [Physical audit](proof/cp8-candidate/physical-audit.json)

## Checkpoint 11 — independent original roadway and north portico

CP5 and optional CP8 remain reproducible as previously selected. Add
`--gatti-context` along with `--context --cp8-paving --variant cp5`
to enable a localized reconstruction based on Gatti's original 1895
excavation report/plan. It uses 6,972 physical polygonal road stones,
five source-sized semicircular perimeter cippi with forty actual recessed
sockets, and seven source-anchored brick piers with four reconstructed
arcade openings and a backing wall. The source establishes a minimum
4.50m exposed road width; the 6.40m wider band, shoulder, superstructure,
socket dimensions, aging and finish are explicitly inferred. There is
**no Ludus Magnus dependency**, and this does not introduce speculative
larger Baths or disputed arch locations.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --gatti-context --compare-gatti --gatti-second-view --render \
 --view gatti-road-portico --out out/cp11 --width 640 --height 480 \
 --samples 12 --threads 1 --sun-elevation 37 --sun-azimuth -25 \
 --exposure -.65 --sun-energy 2.8 --world-strength .40
```

Actual same-camera/daylight raw images and a translated 2.59m view
confirm the localized visible road and portico improvement, with all
physical support/clearance/arch/socket probes passing. The setting
remains sparse, pale, noisy and incomplete far beyond the local source
evidence; it is not a lifelike or complete ancient city yet.

- [Primary sources, chronology, reproduction and actual result](CP11-INDEPENDENT-GATTI-NOTES.md)
- [Actual matched and translated raw render comparison](proof/cp11-candidate/comparison.jpg)
- [Physical audit and selection](proof/cp11-candidate/decision.json)

## Checkpoint 13 — optional source-specific northern entrance

Add `--north-portal` to the CP11 command (`--variant cp5 --context
--cp8-paving --gatti-context`). The local widened north arch uses the
Codex Coner 8.5:7.4 measured antiquarian relative width. It adds 291
solid substantial travertine flooring blocks based on the original
excavation material/thickness evidence, red/white plaster and marble
cladding interpretation, and original physical stucco frame geometry
informed by the public-domain Caylus engraving after da Udine.
Exact ancient block layout, paint and panel dimensions are not known,
and the original figurative stuccos are not recreated. All prior CP11
options remain valid with the flag absent.

The actual same-camera, same-daylight CP11/CP13 comparison and native
translated view passed physical clearance and demonstrate the localized
portal gain. Prominent raw sample noise, dark incomplete interior,
unfinished stucco relief and schematic surrounding architecture remain
far from lifelike. This is not a delivered imperial route or complete city.

- [Historical source and QA notes](CP13-NORTH-PORTAL-NOTES.md)
- [Actual matched and translated raw comparison](proof/cp13-candidate/comparison.jpg)
- [Original physical audit](proof/cp13-candidate/physical-audit.json)
- [Translated physical audit](proof/cp13-candidate/translated-physical-audit.json)
- [Decision and exact proof hashes](proof/cp13-candidate/decision.json)

## Checkpoint 16 — optional source-scaled articulated annular arcade

The CP13 configuration remains unchanged by default. For a more
defensible arcaded walking interior, add **both** flags
`--source-annular --articulated-arcade` to the CP13 command.
Their paired source foundation relocates the two outer bearing
rings to approximately 7.74m and 14.00m from the external wall,
using the public-domain Taylor/Cresy 1822 plan with explicit
relative-reading uncertainty. Neither constant all-round ring
depth nor exact ancient masonry dimensions are measured facts.
The combined option has 480 repositioned arches, six actual vaults,
240 extra floor blocks and broad physical masonry articulation:
400 pier faces, 400 pilaster faces, 474 jamb returns and 160 curved
transverse vault bands. These add 25,076 individual new stone
pieces with real geometry and beveled joints; CC0 photographic
generic stone grain is an explicitly qualified modern analogue,
not Roman site photogrammetry. CP14 deeper tunnel is excluded.

Reproduce either actual walking-height camera:

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --gatti-context --north-portal --source-annular --articulated-arcade \
 --render --view annular-north-eye --out out/cp16 --width 640 \
 --height 480 --samples 8 --threads 1 --sun-elevation 28 \
 --sun-azimuth 65 --exposure .65 --sun-energy 2.8 --world-strength .4
```

Use `--view annular-north-translated` for the second 2.418m
independently verified view. Both actuals pass 640 floor-support,
640 walking-segment, 640 overhead-vault, 160 daylight-path checks
and all 400 pier, 474 return and 160 vault-band new geometry rays.
The original CP13/CP15 comparison raw images were archived on the
previous branch and their exact camera/settings verified when
pairing with CP16. The new curved banded ceilings and genuine
stone joints hold up under room-scale camera translation. The
images remain visibly noisy and schematic, with empty incomplete
surroundings and absent deeper routes/cavea, not lifelike.
This is a selected scoped architectural enhancement, not an
interactive deliverable or survey of exact historic appearance.

- [CP15 measured-plan relative source and tests](CP15-ANNULAR-NOTES.md)
- [CP16 primary artifact, material provenance, and physical tests](CP16-ARTICULATION-NOTES.md)
- [Actual matched CP13, CP15 and CP16 renders](proof/cp16-candidate/comparison.jpg)
- [Actual translated raw image](proof/cp16-candidate/annular-north-translated.png)
- [First physical audit](proof/cp16-candidate/physical-audit.json)
- [Translated physical audit](proof/cp16-candidate/translated-physical-audit.json)
- [Decision and exact proof hashes](proof/cp16-candidate/decision.json)

## Optional lower arena / spectator landing pilot — CP21

The previously selected exterior/arcade experience remains the
default. CP17 reconstructed a source-relative arena and partial
lower grand flight, CP20 introduced bounded recessed spectator
passage openings and CP21 provided source-informed differentiated
marble finishes and shallow panel/cornice geometry. This combination
is selected only as an **optional, incomplete** arena architecture
pilot, not a connected route, exact historic reconstruction or
lifelike experience. The experimental CP18 wedge-seat geometry is
not included. CP19 supplied a physically plausible illustrative
afternoon direction, not a documented ancient date/hour.

Reproduce the verified two actual matched poses:

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --gatti-context --north-portal --source-annular --articulated-arcade \
 --arena-cavea --spectator-access --finished-cavea --spectator-view \
 --render --view arena-eye --out out/cp21 --width 640 --height 480 \
 --samples 8 --threads 1 --sun-elevation 55.53843321268785 \
 --sun-azimuth 223.82815577351818 --exposure -.35 --sun-energy 2.8 \
 --world-strength .4
```

CP20 same-camera earlier proof and CP21 candidate match exact
camera/exposure/raw sampling settings. The spectator landing view
now reads individual curved rows more clearly, with warmer marble
and separated podium/wall material. Arena floor eye-level view
still appears overly flat and all raw images are noisy; upper bowl,
crowds, historic surroundings, full lighting and connected route
remain incomplete. Actual CP21 checks reproduce exact CP20
physical results: 688 seat supports (668 marble + 20 exact
predeclared joint IDs), 1,376 tread supports (988 exposed old
treads, 384 deliberately replaced recess floor supports, four
source-modeled threshold intersections), 384 each actual floor,
head and shoulder clearance probes, 20 upper apertures and 40
threshold steps; supported spectator camera eye heights ~1.65m.
Three legacy count-only gates (669 marble, 992 uncovered stair,
80 opaque backing) remain explicitly false because specific
physically intentional seams/raised threshold/door apertures are
independently tested instead. All failures and exact predeclared
identity diagnostics are retained in CP20 source proof. No claim
of full historical route or traversable connection.

The modern CC0 source material analogues and source-specific
inferences are not ancient measured stone or proven exact color.
All new marble panels, cornices and seat source dimensions are
qualified in corresponding notes. No modern damage or arbitrary
ornament has been inserted.

- [CP17 source and cavea limits](CP17-CAVEA-NOTES.md)
- [CP20 source, physical corrections, and passage scope](CP20-SPECTATOR-ACCESS-NOTES.md)
- [CP21 finish source and CC0 provenance](CP21-CAVEA-FINISH-NOTES.md)
- [Actual paired arena and spectator comparison, CP20 left / CP21 right](proof/cp21-candidate/comparison.jpg)
- [Actual raw spectator render](proof/cp21-candidate/spectator-landing-eye.png)
- [Exact final physical audit](proof/cp21-candidate/physical-audit.json)
- [Verified decision and raw hashes](proof/cp21-candidate/decision.json)

## Checkpoint 22 — optional bounded summit portico

Add `--summit-portico` to the complete CP21 flags for a source-informed
upper gallery with 80 pier-centred stone columns, a physical roof and
four modeled timber rows. The historical portico form and wooden
seating are documented by official archaeology; the surviving
capital fragments are mostly from the Severan rebuild and not evidence
of exact late-Flavian dimensions. Roof, ornament-free profile,
wood species, row count and precise placement are reconstruction
hypotheses. No connected spectator route or access to the summit is
claimed. Older flags without CP22 are unchanged.

Both matched actual raw 640×480 arena and spectator renders use the
exact CP21 settings: 8 undenoised samples, 1 CPU thread, exposure -.35,
sun 2.8, sky .4, illustrative elevation 55.5384332127° and azimuth
223.8281557735°. The new upper gallery visibly differentiates the
formerly plain upper wall with colonnade shadow and coherent depth in
both views. The rest of the bowl still reads flat, pale and noisy;
this is a scoped optional structural gain, not lifelike realism.

All previous CP21 physical gates remain identical. New gates pass:
80 shaft intersections, 80 between-column clear apertures, 80 actual
existing-deck supports, 320 timber-row supports, and 80 roof intersections.
The original false deck classifier failed all 80 rays despite actual
support at their exact expected elevation. Its original log is retained;
only the exact source object identity was corrected, without changing
the rays or tolerance. The first raw and audit were durably archived;
the second raw was rerendered after workspace reset with identical
settings, camera and unchanged physical gates.

- [CP22 source and uncertainty](CP22-PORTICO-NOTES.md)
- [Actual matched raw comparison](proof/cp22-candidate/comparison.jpg)
- [Raw arena view](proof/cp22-candidate/arena-eye.png)
- [Raw spectator view](proof/cp22-candidate/spectator-landing-eye.png)
- [Arena physical audit](proof/cp22-candidate/arena-physical-audit.json)
- [Spectator physical audit](proof/cp22-candidate/spectator-physical-audit.json)
- [Initial failed classifier log](proof/cp22-candidate/initial-ray-gate.log)
- [Exact selection decision](proof/cp22-candidate/decision.json)

## Checkpoint 27 — optional actual guided render-quality workflow

The previously attempted Blender-native compositor denoising in CP26
was RGB-identical pass-through on this cloud Blender build. CP27
proves a working optional external **official OIDN** CPU filter using
actual same-render linear Cycles beauty, albedo and normal buffers,
not generated guide images or geometric/detail reconstruction.

Actual CP16 eye-height sample maximum 16, one CPU thread and exact
640×480 camera/light/exposure settings, all old physical checks
unchanged. The official digest-verified OIDN v2.5.1 CPU high-quality
RT filter completed in 1.219s; AgX raw roundtrip mean/max difference
0.452/2 8-bit code passed the frozen .5/3 tolerance. Two fixed stone
edge locations remained exactly unchanged, with approximately 4–10%
edge gradient attenuation. The filtered result is dramatically
less speckled, although materials, architectural completeness,
historical uncertainty and final visual realism remain unfinished.
Noise filtering does not create measured detail or establish
historical accuracy.

Use `--export-denoise-guides` on the original scene flags to export
actual raw PNG, 32-bit EXRs and exact equivalent PFMs. Follow
[CP27 notes and reproducible filter procedure](CP27-OIDN-NOTES.md),
the checksum-verified official [runtime provenance](proof/cp27-candidate/runtime-provenance.json),
and the original matching CP16 camera/lighting parameters. The
tool's official binary is not included. Actual same-render guide
and filtered HDR data are recoverable from their respective
[guide manifest](proof/cp27-candidate/guide-shards/manifest.json) and
[filtered manifest](proof/cp27-candidate/filtered-shards/manifest.json):
concatenate numeric `part-*` files, check archive SHA256, unzip and
check exact buffer hashes. Neither scene geometry nor default
render flags depend on this optional workflow.

- [Actual raw vs official guided OIDN, same AgX conversion](proof/cp27-candidate/comparison.jpg)
- [Original actual Cycles raw PNG](proof/cp27-candidate/annular-north-eye.png)
- [Actual filtered display PNG](proof/cp27-candidate/oidn-display.png)
- [Actual raw guide export audit](proof/cp27-candidate/guide-export-audit.json)
- [Exact physical audit](proof/cp27-candidate/physical-audit.json)
- [Actual OIDN and color-roundtrip verification](proof/cp27-candidate/oidn-verification.json)

## CP28 — optional localized gallery finish

Add `--gallery-wrap-plaster` to the existing CP16 gallery flags
(`--variant cp5 --context --cp8-paving --gatti-context --north-portal
--source-annular --articulated-arcade`) for an explicitly interpretive
late-Flavian red/ivory plaster treatment on twelve ordinary gallery
bays. It covers approximately 1,369 m² gross incl. real pier cheeks
and radial returns while retaining projecting upper stone, vaults,
mouldings, paving and the special axial entrance. Historical sources
support red/white plaster in ordinary circulation; exact placement,
paint colors and coverage are not measured. CC0 modern plaster maps
provide physical grain only. All 420 actual predeclared coating
intersection checks passed after correcting the real core enclosure;
the original failure is retained. Existing scene options and default
geometry remain unchanged.

- [Exact first actual 16max raw/processed match vs CP27](proof/cp28-candidate/comparison.jpg)
- [First actual physical and camera settings](proof/cp28-candidate/matched-settings.json)
- [Independent 2.418m translated actual raw](proof/cp28-translated/annular-north-translated.png)
- [Translated physical settings](proof/cp28-translated/translated-settings.json)
- [Translated guide diagnostic](proof/cp28-translated/failed-guide-exr-diagnosis.json)
- [Source and physical notes](CP28-GALLERY-WRAP-NOTES.md)

The first actual guide filter passed the unchanged AgX equivalence
gate; the translated view is raw only because the strict albedo-guide
range check failed in the visible sky region. Original translated
EXRs (losslessly sharded), failed invocation, and numerical range
diagnosis are preserved, not clamped. The 16max translated viewpoint
has no matched baseline at that position; it is independent physical
persistence only. This is not a historically exact finish, continuous
runtime walkthrough validation, or complete lifelike experience.

## CP47 — optional east gate masonry/epigraphy

For the isolated CP46B Dolabella gate/Clivus source-direction hypothesis,
add `--source-east-gate-face` to the existing `render_cp40_gate.py`
options (`--continuous-masonry --clivus-context --neronian-clay-palette
--close-fit-basoli --further-source-arcade --arcade-ground-continuity`).
This preserves the old structural opening and source-relative surroundings,
adds 22 physical east-face spandrel stones, and replaces the exterior skins
of two existing attic stones with original physical Roman-capital relief
based on Ficoroni's 1709 print of CIL VI 1384. The printed relative line
arrangement is documented; exact ancient letter height, groove profile,
stone courses and age-wear are inferred rather than surveyed. No modern
photographic texture or damage is copied. The incision remains very faint
and not reliably legible in the actual 640px views. The old default and all
preceding scene flags remain reproducible.

- [Exact matched wide actuals](proof/cp47-candidate/comparison-wide.jpg)
- [Exact matched 1.65m eye architectural inspection actuals](proof/cp47-candidate/comparison-detail.jpg)
- [Matched physical and camera audit](proof/cp47-candidate/comparison-detail.json)
- [Source, license and limitations](CP47-EAST-GATE-SOURCE-NOTES.md)
- [Original public-domain source print](assets/cp47-source/ficoroni-p30.jpg)

All 2,552 qualified wide and 2,593 qualified inspection actual ray checks
passed; the three previously qualified legacy false classifications remain
explicit. The narrow FOV32° inspection is a special source-detail camera
on the existing supported pad, not a new travel route or gameplay FOV.
No overall lifelike realism or exact historical appearance claim.


## CP52 — optional single representative upper-arcade statue

The first-century imagery and archaeology document statuary in Colosseum
arcades, but the original identities, positions, dimensions and paint of
particular lost figures remain uncertain. This option uses **one**
CC0 Statens Museum for Kunst digitized plaster cast KAS644 after a
Roman marble c. 30 BCE, at the catalogue height 1.92 m, with an inferred
neutral marble finish and pedestal on one pre-existing sill. It is not
the original Colosseum figure or a reconstructed decoration programme.
The source scan is reduced to 148,196 triangles, with source-correlated
4,516,650-corner RMS 3.19 mm, p95 ≤5 mm and max9.35 mm quantization error.
No modern surface color is reproduced as historical evidence.

Run the selected optional decor with the unchanged CP5 exterior/context
and the supported upward normal-eye inspection:

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 -P render_scene.py -- --variant cp5 --context --upper-arcade-statue --render --view cp52-upward-eye --out out/cp52 --width 768 --height 576 --samples 12 --threads 1 --sun-elevation 32 --sun-azimuth -105 --exposure -.65 --sun-energy 2.8 --world-strength .31
```

Remove only `--upper-arcade-statue` for the same-camera baseline;
other preceding CP5/CP16/CP22/CP28/etc flags and defaults are unchanged.
This option is independently scoped to CP5 exterior/context, not advanced
interior or Gatti-context variants.

- [Exact source qualification and rights](docs/CP52-arcade-statuary-source-qualification.md)
- [Source reduction and metric geometry audit](assets/cp52-statues/KAS644-reduced.json)
- [Exact upward baseline actual](proof/cp52-upward-baseline/cp52-upward-eye.png)
- [Exact upward candidate actual](proof/cp52-upward-candidate/cp52-upward-eye.png)
- [Matched candidate physical audit](proof/cp52-upward-candidate/physical-audit.json)
- [First ordinary close actual with limited statue visibility](proof/cp52-candidate/stone-terrace-detail.png)

480 prior exterior checks unchanged, 13/13 standing-camera checks in
both actuals, 9/9 sill support, 25/25 source-correlated first-hit/miss rays
and 240/240 repeated old walkway and opening checks. The source statue is
clearly visible against the central Ionic recess at the upward view but
small/cropped in the original near view. Overall architecture is still
pale/noisy and incomplete; localized detail only, no scene-wide lifelike
realism or connected travel route claim.


## CP53 — optional source-supported upper cornice and wooden mast frame

The original 1540 Serlio Book III woodcut (printed LXIX) and adjacent text
(LXVIII), early measured Codex Coner drawing, and archaeological records
support three mast brackets per pilaster bay and actual channels through the
crowning cornice. The simplified prior solid placeholders are optionally
replaced with 240 physical corbel pockets, matching open cornice slots, and
240 illustrative square timber masts. The surviving socket size range and
documented dimensional analog constrain the 0.40 m mast section and 0.44 ×
0.42 m channel. Source-relative corbel placement is inferred from the later
archival drawing; the representative total mast length (7.5 m), upper taper,
finish, profile and exact ancient offsets remain uncertain. No awning,
ropes, rigging, operational or structural feasibility claim.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 -P render_scene.py -- --variant cp5 --context --cp53-camera-check --velarium-masts --render --view wide-context --out out/cp53 --width 768 --height 576 --samples 12 --threads 1 --sun-elevation 32 --sun-azimuth -105 --exposure -.65 --sun-energy 2.8 --world-strength .31
```

Remove only `--velarium-masts` to reproduce the exact matched default
baseline (the option is scoped to CP5 exterior/context). Previously
selected defaults remain reproducible; CP52 statuary and CP53 mast frame
were validated independently, not as a combined scene. No new route claim;
the wide exterior camera stands on the existing illustrative context
ground, not a surveyed ancient road.

- [Original Serlio text page LXVIII](assets/cp53-source/serlio-n73.jpg)
- [Original Serlio woodcut LXIX](assets/cp53-source/serlio-n74.jpg)
- [Source ledger and uncertainty](docs/CP53-velarium-source.md)
- [Physical preflight](docs/CP53-physical-preflight.md)
- [Exact unchanged baseline raw](proof/cp53-wide-baseline/wide-context.png)
- [Exact mast candidate raw](proof/cp53-wide-retry/wide-context.png)
- [Actual physical proof](proof/cp53-wide-retry/physical-audit.json)

Baseline and candidate matched camera, lighting and raw12 sampling.
480 prior actual ray values identical, 93/93 standing/original-attic gates
and 960/960 mast/stone/through-channel/support gates; zero validation
repairs. The upper silhouette is more historically representative and
coherent in the wide actual, but some central mast tips reach the upper
image edge, repeated masts remain schematic, and the scene is bare/noisy.
No scene-wide or exact historic photorealism claim, and the additional
approach view was not rendered.
