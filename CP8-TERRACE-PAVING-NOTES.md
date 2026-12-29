# CP8 — actual near-ground travertine relief and walking candidate

The CP7 photographic surface alone did not noticeably resolve walking
quality. CP8 concentrates on geometry: the actual ground visible under
the user's feet. Historical interpretation, dimensions, and physical
validation are distinct.

## Archaeological anchor

The archaeological park's [restored southern ambulatory research](https://colosseo.it/en/southern-ambulatories/)
describes the original blocks exposed in a section of the southern
ambulatory, with some about 0.90 m thick and others estimated about
0.45 m over preparation platforms. It also identifies the travertine
respect-area outside the raised crepidoma, observable around the
north-east boundary stones and toward arches VI–XVIII. The park's
[archaeological floor restoration](https://colosseo.it/en/restauri/colosseum/restoration-of-the-floor-surfaces-in-piazza-del-colosseo/)
describes the original blocks and underlying preparation.
The [2026 project statement](https://colosseo.it/sito/wp-content/uploads/2026/03/Comunicato-Stampa_ambulacri-Colosseo.pdf)
distinguishes modern paving from original remains. The modern design's
[project record](https://divisare.com/projects/553857-stefano-boeri-interiors-simona-murrone-colosseum-enhancement-and-revitalization-of-the-southern-ambulatory-areas)
describes modern regular bays combined with compensation bands to
negotiate curvature; it is a contemporary design, **not evidence of
the exact original respect-area slab pattern**. Ancient extent,
travertine material, and raised crepidoma are supported, but original
outer pavement width/composition at each slab, surface roughness,
tightly fitted joint widths and exact orientation remain inferred.
No image or document illustrations from these sources are redistributed.

The candidate uses the original CP5 extent .90–17.50m and identical
two crepidoma step bands. Its large travertine-like slab surfaces
are geometrically staggered inside the 80 arch-axis sectors. A set
of regular and narrower compensation rows tests a plausible layout
while explicitly distinguishing the modern restoration inspiration.
6146 independent block volumes have 0.83–1.96 m tangential widths;
row widths vary 0.64–1.39 m. Actual modest 4–9mm fitted gaps,
10–19mm shallow chamfer shoulders, clipped corners and millimetre-scale
top plane variation provide physical self-shadow, not painted grooves.
These dimensions are chosen for a near-ground visibility trial on a
young intact monument, not measured Roman paving dimensions. The
hidden .075 m visible-mesh slab skin is closed but **not** a model of
archaeological foundation thickness; historic inner-block thickness
cannot be transferred without proof to the outside respect area.
The earlier solid mortar backing remains to keep all joints physically
supported. No modern paving pattern, repairs, discoloration or
engraved modern guide numbers are projected over the actual blocks.

## Material, resource rights and validation

The candidate reuses eight aligned maps from CP7's manually isolated
[Poly Haven White Sandstone Blocks 02](https://polyhaven.com/a/white_sandstone_blocks_02)
source (Rob Tuytel, [CC0](https://polyhaven.com/license)), verified
SHA-256. The alternative mineral texture is a generic **sandstone
analogue**, not archaeological travertine photoscan. Earlier 7 paving
material batches are replaced by a simple two-photo-map + single
broad mineral-noise variation shader with plausible matte roughness.
No extra CP7 shader lobe stack or material changes to the architecture.
The source package's other maps remain documented in CP7 history,
but only eight maps used by this pilot are bundled here. The reproducible
CP7 extraction code retained from that branch describes the paired
crop derivation. A separate source fetch is needed to rerun that
extraction; the actual render uses bundled derived hashes offline.

Isolated generator: 6,146 slabs, 151,344 vertices and 276,184 triangles
including unchanged crepidoma bands, finite/index checks passed.
A separate actual physics check will test all 672 predefined slab
centers, side joints and row joints, plus 81 consecutive 0.10 m eye
segments. Previous whole-lap physical, architecture and fountain
checks also remain enabled.

The camera is a fixed eye-height view at a 6.7-m lateral terrace
distance, looking obliquely along the actual arch sequence and down
toward floor. The displaced camera travels +2 m in arc length;
no projected ground photograph. Candidate and CP5 baseline same camera,
existing unchanged other geometry, time/exposure, samples, sun/sky.
The same scene first renders candidate, restores exact original CP5
paving objects (mesh+material) for baseline, then restores candidate
and renders the translated view. Preserve each output independently,
even if the final translated view hits the runtime cap. No denoiser.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --compare-cp8 --cp8-second-view --render --view terrace-ground-pilot \
 --out out/cp8 --width 640 --height 480 --samples 8 --threads 1 \
 --sun-elevation 27 --sun-azimuth -112 --exposure -.65 \
 --sun-energy 2.8 --world-strength .32
```

The pre-render isolated audit was marked unselected. See the actual test and subsequent scoped selection below.

## Actual matched and translated physical test

All three raw images completed, 640×480, eight Cycles samples, one
CPU thread. Candidate 26.18 s, same-camera CP5 baseline 29.47 s,
translated candidate 25.12 s. Exact camera, scene lighting and exposure,
sample count and all non-paving geometry/materials match in the first
two. The translated camera is 2.186 m away from the hero position and
not a matched baseline. Displayed peak 1058.58 MiB, zero mesh repairs.

All prior 1,099 physical checks passed. All 672 additional floor
rays passed: 224 slab centers, 224 side joints, 224 row joints, with
actual floor-hit heights -0.4900 to -0.4275 m. All 81 walking-height
segments were unobstructed. This proves support and clearance for
the tested paths, not a historical ground-plane survey or interactive
engine delivery.

The actual near walking image replaces the earlier long dark
concentric grooves with more articulated physical, staggered stone
edges. The translated view verifies that detail persists in 3D.
Overall colors remain too uniform, sky and geographic surroundings
are sparse, and raw sampling noise is pronounced. No historical
photometric ground truth or photorealism claim. CP8 is selected as an optional
physical paving alternative on main; without the flag the CP5 base is
unchanged. Selection is limited to this localized alternative, not a finding of exact
ancient geometry or old-age wear.

- [Actual three-view comparison](proof/cp8-candidate/comparison.jpg)
- [Same-pixel raw ground crops](proof/cp8-candidate/detail-comparison.jpg)
- [Original candidate](proof/cp8-candidate/terrace-ground-pilot.png)
- [Original CP5 baseline](proof/cp8-candidate/terrace-ground-pilot-cp5-baseline.png)
- [Original translated view](proof/cp8-candidate/terrace-ground-translated.png)
- [Physical audit](proof/cp8-candidate/physical-audit.json)
