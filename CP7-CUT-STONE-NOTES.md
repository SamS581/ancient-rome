# CP7 — physical, photographic cut-stone analogue pilot (candidate)

The CP6 contextual Baths of Titus studies remain unselected: more
architectural mass by itself did not establish lifelike appearance.
CP7 isolates the near walking-height CP5 colosseum surfaces, retaining
its exact architecture and physical route. No claim is made that modern
stone matches the shade, quarry deposit, surface finish or wear of
the amphitheatre circa 84 CE or late-Flavian ca.95–96 CE.

Two generic, licensed asset sources provide real surface detail:
[White Sandstone Blocks 02](https://polyhaven.com/a/white_sandstone_blocks_02)
(Rob Tuytel, source map width 2 m) and [Stone Floor](https://polyhaven.com/a/stone_floor)
(Dimitrios Savva, source width 1.8 m) from Poly Haven, verified
[CC0 1.0](https://polyhaven.com/license). The site material is not
ancient travertine or a Roman pavement survey. The 2K image files'
publisher MD5 and local SHA-256 are verified. The preparation program
extracts four selected interior sample regions from each source with
paired color, bump/displacement and roughness; joints, mossy edges,
and obvious foreign marks are excluded. Mirrored extension avoids
hard edge seams; two decorrelated per-material samples are mixed via
a broad continuous 3D noise field to suppress repeated mirror motifs.
All 24 derived maps carry their source crop, approximate metre extent,
and exact output SHA-256. No asset's modern masonry pattern is
projected over a reconstructed stone course. The actual geometric
joints and ashlar profiles remain the earlier independently verified
physical meshes. More polished shafts retain lighter blending and
smaller physically shaded relief; rough flooring and volcanic-stone
approximations retain their own palette rather than using brown/green
source paver color. Some modern stone texture variation is deliberately
muted as a younger intact monument analogue rather than a ruin.

A separate real cliff photoscan (ambientCG Rock055) was inspected
and rejected: strong yellow and green strata were unsuitable as
dressed monument stone. It is not included as a bundled asset.

Predeclared actual A/B uses the CP5 walking-height terrace camera
and changed materials only. One scene restores the original
CP5 material instances for the baseline. For the near-lit facade,
the chosen sun/exposure settings are fixed for both A/B frames.
The scene uses actual bounced light from Cycles, not a painted
shadow texture. A previous matched CP5 camera also allows separate
comparison with earlier illustrative lighting, but that is not the
controlled material comparison. Raw sample noise is not hidden or
silently filtered.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp7-material \
 --compare-cp7 --render --view stone-terrace-detail --out out/cp7 \
 --width 640 --height 480 --samples 12 --threads 1 \
 --sun-elevation 38 --sun-azimuth -133 --exposure -.85 \
 --sun-energy 3.0 --world-strength .42
```

The changed sun is chosen to show surface relief from the fixed
camera; it is not an exact historical sunlight timestamp.
The bounded one-thread actual comparison is pending, not selected.

## Actual output and bounded-run outcome

The candidate’s original 640×480 frame completed in 66.99 seconds,
12 raw samples, with displayed peak of 1017.50 MiB. All previously
verified 1,099 physical checks passed, zero mesh corrections, 31 material
batches changed, and unchanged geometry. The original CP5 materials
were restored for the second rendering, but the 120-second total cap
stopped that run before completion. There is **no completed matched
baseline image** at this lighting/sample configuration. No visual
A/B improvement or error metric is claimed.

Compared informally with earlier CP5 pixels at different illumination,
the candidate remains visibly too smooth and regular, with pronounced
sample noise and sparse foreground. The actual photo detail does not
yet create convincingly lifelike stone at walking distance. This
candidate remains unselected; the CP5 main scene is unchanged.
Next test a physically beveled ground surface and simpler,
more efficient material with larger visible structures; retain a
separately rendered same-light CP5 baseline before evaluating changes.

- [Original candidate pixels](proof/cp7-candidate/stone-terrace-detail.png)
- [Actual physical audit](proof/cp7-candidate/physical-audit.json)
