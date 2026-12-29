# CP13 north axial entrance: source-specific aperture and finish

An independent optional localized physical pilot directly on selected CP11.
No Oppian or Ludus candidate dependency. The three central northern bays
are a particularly useful subject: the actual north passage has surviving
stucco fragments and measured antiquarian width evidence. The objective is
a close, materially credible walking-level threshold and aperture rather
than another conjectural grand facade.

## Verified source constraints

- [Soane Museum Codex Coner, SM volume 115/41a](https://collections.soane.org/ARC16675)
  describes Bernardo della Volpaia's c.1513/14 recorded central north
  arch width 8.5 braccia versus 7.4 adjacent. Use the ratio 1.148649,
  not a claimed exact meter conversion or as-built Flavian survey.
  Existing 4.20m regular arch width remains fixed, giving the new
  modeled northern aperture 4.824m before thin plaster and stone cladding.
  Surviving/recorded condition and partly buried grade are not original.
  [Ground-level quadrant, SM volume 115/3a](https://collections.soane.org/ARC17643)
  supports circulation through multiple annular corridors and radial
  passages. Existing approximate inner rings are preserved. The special
  imperial route is not complete beyond the outer modeled galleries.
- [Colosseum Archaeological Park's actual excavation and restoration
  report](https://colosseo.it/en/southern-ambulatories/) documents original
  large travertine floors in the two outer galleries, blocks approximately
  0.90m thick and thinner 0.45m blocks on platforms in unloaded areas.
  It separately describes original crepidoma and surrounding travertine
  respect area. The archived evidence applies to excavated southern
  sectors; the northern local alternative uses these thicknesses as
  construction analogues, not a measured exact historic slab arrangement.
  The underlying original lime/pozzolana preparation was not exposed
  walking surface. Modern 2026 reconstruction slab grid is not copied.
- [Original Flavian finish and stucco conservation, PArCo](https://colosseo.it/en/event/the-colosseums-stucco-decorations-live-restoration/)
  attests red and white plaster for galleries, marble cladding and
  decorated stuccoed vaulted ceilings in privileged approaches, with
  remnants at north entrance and adjacent arch 38. It distinguishes
  original inauguration-period stucco from later Severan additions.
  Specific panel dimensions, hues, quarry, their original position and
  color are not known; no later additions reconstructed.
- The Metropolitan Museum of Art's **public-domain-marked** ca.1729
  Caylus etching after Giovanni da Udine, accession 60.708(10),
  [object 818446](https://www.metmuseum.org/art/collection/search/818446),
  is an actual historical source for framed arched stucco panels,
  shallow ornamental band profiles and rosette-like junction motifs.
  The full source image was visually inspected in the collection.
  Its complex depicted mythological scenes are **not** reconstructed
  by extruding black ink or painting an invented scene. Only the
  frame/rosette arrangement is interpreted on the outer entrance
  barrel, with centers deliberately unfinished. Exact documented
  panel placement cannot be inferred from this plate alone. No source
  drawing or copyrighted photo is embedded in any 3D material.
- Existing generic licensed CC0 Poly Haven modern mineral and marble
  maps are used as texture analogues with physically scaled box
  mapping; the red/white mineral plaster is original procedural
  texture. No claim of exact ancient polychromy or a modern photograph
  as a measured Flavian wall reflectance.

## Candidate and physical test

Isolated 15,232 vertices / 23,050 triangles. One physically wider outer
arch body including 20 voussoirs and raised bands; original column,
cornice, surrounding geometry and all inner rings retained. The
original north arch body is partitioned in separate material batches
only where the option is enabled, and can be exactly restored for A/B.
A first-order isolated digest test proved aggregate position and oriented
face tuples equal by original material, exact RNG state and original
counts across seven split groups; untouched default unchanged.

291 substantial floor blocks (233 x 0.45m, 58 x 0.90m), six outer and
four inner cladding modules, 15 physical nonfigurative stucco frames,
8 rosette junctions. Original outer steps remain. This intentionally
leaves the deeper route closed at the seating-support ring rather than
claim a complete functioning original imperial circulation path.

Actual fixed camera A/B and translated eye-height geometry test, in
illustrative oblique north-easterly sun to illuminate real arch depth
and the shadows of the stone threshold. The exact daylight is not a
historical reconstructed hour. No baseline from different exposure is
used. 48 floor probes, 165 radial eye segment clearance probes, five
wider aperture rays, two retained jamb rays, three eye heights and
all prior CP11 probes are predeclared. Raw 12-sample 640x480 renderer
motion and perspective only (no post-processing, no denoising).

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving --gatti-context \
 --north-portal --compare-north --north-second-view --render \
 --view north-portal-eye --out out/cp13 --width 640 --height 480 \
 --samples 12 --threads 1 --sun-elevation 28 --sun-azimuth 65 \
 --exposure -.65 --sun-energy 2.8 --world-strength .40
```

Candidate remains unselected until actual same-pose comparison; no
photorealism or accurate complete interior claim.

## Actual fixed-pose comparison (translation pending)

The original candidate and matched CP11 baseline raw renders completed
within the 150s one-thread cap, at 640×480, 12 samples, 49.99s and
approximately 48s respectively. The translated render started, but the
hard cap interrupted it (exit 124, no image). **No translated visual
test has completed; candidate remains unselected.** No extra rendering
was launched after cap. Physical rays for all three virtual eye positions
were completed before rendering.

All 48 floor support rays hit (45 actual new travertine floor blocks,
three acceptable underlying support joints), 165 radial eye-path segments
were clear, five widened aperture rays were clear and two adjacent
jamb rays hit solid masonry. All three camera eye heights measured
1.650–1.652 m above actual surface, zero mesh corrections and every
earlier physical check passed. Baseline restores all seven original
north arch material batches and excludes only independently added geometry,
retaining CP11 road and other selected options. The same camera, lighting,
exposure and sample settings are exact.

The widened portal and red/white framing are visible in the actual
matched comparison, but not enough to claim photorealism: interior
depth remains schematic and dark, stucco detail is barely visible in
the raw noise, no figural scenes or complete privilege passage exist
and adjacent external spaces need additional work. The translated
candidate must complete before any localized selection.

- [Actual matched A/B](proof/cp13-candidate/comparison.jpg)
- [Original candidate physical audit](proof/cp13-candidate/physical-audit.json)
- [Exact matched baseline audit](proof/cp13-candidate/north-baseline-audit.json)
- [Decision and raw hashes](proof/cp13-candidate/decision.json)

## Translated view completed, localized selection

The subsequent separately bounded 95s translated-only run exited 0.
The actual raw translated image completed 53.23s, 19.93s build,
same 640×480 and 12 samples. Exact physical geometry/material
counts, camera definitions and CP8/CP11/north audits match the
first run, with all 48+165+5+2 rays and three camera eye heights
passing again. Candidate/baseline and translated share exact
daylight and sampling. The translated location advances just over
2.5m closer with lateral displacement, and the side panels, stone
joint and portal edges remain coherent in the actual image.

This is selected **only as an optional localized north portal
interpretation** because it meaningfully demonstrates the source-supported
wider opening and materially differentiated side walls and threshold, with
stable translated physical perspective. The bare panel centers,
unreconstructed original figural relief, dark schematic deeper gallery
and prominent raw noise do not meet the lifelike goal. Prior CP11
remains unchanged whenever this optional flag is absent. No actual
ancient image or historical precision claim.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving --gatti-context \
 --north-portal --render --view north-portal-translated --out out/cp13-translation \
 --width 640 --height 480 --samples 12 --threads 1 \
 --sun-elevation 28 --sun-azimuth 65 --exposure -.65 \
 --sun-energy 2.8 --world-strength .40
```

- [Actual CP11/CP13 and translated comparison](proof/cp13-candidate/comparison.jpg)
- [Translated physical audit](proof/cp13-candidate/translated-physical-audit.json)
- [Selection manifest and hashes](proof/cp13-candidate/decision.json)
