# CP4 candidate — real-scale surface and visible relief benchmark

The main CP3 geometry is preserved exactly for the first paired comparison.
The goal is visible close-range material quality, not another expansion of
unsubstantiated city geometry or a higher checkpoint count.

## Historical and material evidence

- Oxford University Museum of Natural History's
  [Corsi Collection catalogue](https://www.oum.ox.ac.uk/corsi/catalogue/classi/)
  explains the cavities and properties of Tivoli travertine, widely used
  in Rome. This supports fine porous, layered calcitic stone rather than
  a smooth uniform gray shell. Actual ancient Colosseum stone reflectance,
  quarry-layer orientation and finishing pattern are not measured.
- [Parco archeologico del Colosseo](https://colosseo.it/en/restauri/colosseum/restoration-of-the-floor-surfaces-in-piazza-del-colosseo/)
  verifies the thick travertine paving and its present material
  conservation. Modern weathering, vegetation, erosion, spoliation and
  advanced deterioration are **not** copied back into a newly completed
  late-Flavian building. CP4 uses only gentle, plausible use-period dust
  and intrinsic stone/mineral texture; no artificial dark cavity shadows.
- [Geochemical research on central Italian Roman lava paving](https://onlinelibrary.wiley.com/doi/10.1111/arcm.12321/full)
  reports variable volcanically sourced paving composition, including
  historic sites in Rome. The multi-scale variation of our
  basalt-like surface is illustrative, not an attribution of stone from
  a particular quarry in this precise intersection. The route and
  original paving arrangement remain inferred.
- [Parco](https://colosseo.it/en/area/arch-of-constantine-and-meta-sudans/)
  records the Meta Sudans' marble facing and water function. Thin
  subdivided marble cladding seams are an explicitly inferred finish
  hypothesis, confined to the lower cylinder; there is no evidence that
  this particular panel count or course height is original. Axial wet
  sheen is a subtle material variation, not a simulated historic
  fountain hydraulic system. A
  [municipal account](https://www.turismoroma.it/en/node/1032) gives
  the fountain height as 18 m rather than the approximately 17 m in CP3's
  literature. Keep the earlier 17 m candidate and do not claim consensus.

## Method

The same versioned generic CC0 Travertine001, Travertine005 and Marble001
maps from CP2/3 remain in use. No newly sourced textures, photographs or
protected models are introduced. Physical repetition is 1.2 m, with
multi-scale original procedural features and restrained rock-solid material
colors. The optical surface parameters are illustrative, not laboratory
measurements. CP4 uses a physically based, subtly darker and more variable
travertine color/roughness structure; porous grain and micro-bump without
black painted holes; modest stone dust near ground; restrained marble
veining with narrow inferred shallow cladding grooves; wet material
variation; multi-scale volcanic stone grain and roughness. Existing
physically modeled capital relief and arches are retained; stronger
material lighting is evaluated on the unchanged relief.

Every material node parameter is reproducible in `quality_materials.py`.
The render-only comparison is designed to swap material slots on the
same meshes, not to add hidden photogrammetric cards or alter silhouettes.
Both paired views use the same denoising, resolution, samples, light,
exposure and camera. Lower-angle illustrative sun with direct light and
sky matched is a rendering setup, not historic weather/time evidence.
No geometry beyond CP3 is selected in this candidate.

## Nearby context evidence gate

The [Capitoline municipal restoration report](https://sovraintendenzaroma.it/sites/default/files/storage/original/application/b920da476b0f228407f99baac1931d27.pdf#page=3)
explicitly distinguishes the presently visible Ludus Magnus ruins as
second-phase Trajanic, with a floor raised approximately 1.5 m. A modern
map footprint or the Severan Forma Urbis slab does not establish the
original Domitianic three-dimensional complex. It remains excluded.

A promising alternative for the next era-correct context boundary is the
Baths of Titus, dedicated in 80 CE.
[Stanford's scholarly Digital Forma Urbis Romae project, fragment 110](https://formaurbis.stanford.edu/fragment_110.html)
notes the possible (not certain) attribution to the baths, few excavation
remains, the partially surviving stair/portico approach, and the
questionable Palladio plan. It supports a source-constrained candidate
monumental approach and terraced platform, but not independently verified
exact plan or placement. [Platner & Ashby](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Thermae_Titi.html)
report a 105 × 120 m approximate area and 18 m rise from the Colosseum
pavement. Before modeling, improve the geographic anchor and grade, verify
phase-compatible evidence and avoid conflating the later Baths of Trajan.
The Arch of Titus's possible relocation remains disputed and it is not
introduced into the selected scene.

## Predeclared benchmark

- `stone-terrace-detail`: virtual 1.65 m eye height on the existing
  travertine terrace, aimed obliquely at lower facade joints and shaft.
- `marble-fountain-detail`: same virtual eye height by the inferred
  paving, looking toward the lower marble-facing zone. Framing includes
  basalt-like paving in the foreground.

The newly added material parameters and camera definitions are
predeclared before actual rendering; they are not adjusted from a selected
image. Both material variants are rendered using the same light and
denoiser. Material appearance is assessed visually, not an alleged
historic photo error; old physical ray tests must remain valid. Any
unverified benchmark is explicitly candidate-only.

Suggested bounded command:
```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp2 --context --quality-materials \
 --compare-quality --render --denoise --view stone-terrace-detail \
 --second-quality-view marble-fountain-detail --out out/cp4 \
 --width 640 --height 480 --samples 8 --threads 1 \
 --sun-elevation 32 --sun-azimuth -105 --exposure -.65 \
 --sun-energy 2.8 --world-strength .31
```

## Actual result: unselected

The initial denoise attempt reached rendering but the reset Blender build
reported that OpenImageDenoise is not supported. No image from that attempt
exists. The identical no-denoising fallback completed the predeclared
near-terrace candidate and baseline before the explicit 112-second process
cap. The second fountain view began but did not produce a complete image;
there is no fountain material comparison.

The completed images use exactly the same metric camera, 640 × 480,
eight samples, one CPU thread, exposure, 32-degree solar elevation and sky,
with no denoising. CP4 was rendered in 35.46 s; CP3 in 43.88 s. Displayed
Cycles peak was 891.10 MiB. All 26 modified material batches built, all 28
scene meshes required zero repairs, and the earlier 1,099 physical rays
and clearance tests still passed. The raw comparison files and SHA-256
hashes are preserved under `proof/cp4-candidate`.

Visual judgment: the change is only modestly less uniformly pale and
otherwise hard to distinguish from the baseline at the available sample
quality. It does not demonstrate a substantial gain in lifelike realism.
The very close view highlights the repeated sharp ashlar seams, insufficient
architectural profile fidelity and visible Monte Carlo noise. The
candidate remains unselected; CP3 main is unchanged. A stronger next
step is an evidence-backed physical column/capital and fascia profile
revision plus higher-sample actual near-view tests, rather than promoting
an almost indistinguishable shader change. Independent relief source
notes are saved in `CP5-RELIEF-SOURCE-NOTES.md`.
