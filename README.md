# Ancient Rome — Flavian Amphitheatre

**Checkpoint 2: verified physical interior depth, ornamental relief and metric material scale.** Late Flavian Rome, nominally ca. 84 CE (an illustrative post-completion reconstruction; not an authenticated view of that specific year). The project begins at the Colosseum and eventually expands toward the historic Forum as a minimal-interface, lifelike guided exploration.

![Matched actual Blender Cycles comparison, CP1 left / CP2 right](proof/cp2/cp2-comparison.jpg)

![Actual CP1 Blender Cycles close exterior render](proof/east-approach.jpg)

These are actual offline physical renders, not reference photographs, UI mockups, or AI-generated concept images. CP2 replaces the empty third-order backgrounds with actual vaulted geometry and shading. The building still looks diagrammatic and **is not lifelike**. The paving, surface wear and ornament remain approximations, and the surrounding ancient city, statues, people, vegetation, awning and arena are not modeled. The matched wide view has low-sample noise and uses illustrative terrain outside the source-informed terrace. No real-time browser experience, authenticated 84 CE reconstruction, or improvement in close-range material fidelity is claimed.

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

## Direction

Prioritize close eye-height views of physical stone, capitals, terrace
paving and representative upper-tier sculpture, using independent
rights-verified and historically qualified references. Develop the
geographically anchored surrounding late-Flavian urban context, then
test complete connected walking routes and physical lighting. A
separate context research candidate dates to ca. 95–96 CE; it is not
included in this nominal 84 CE CP2 scene and must reconcile the amphitheatre
with the later snapshot before integration.
