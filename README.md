# Ancient Rome — Flavian Amphitheatre

**Checkpoint 1: source-constrained architectural pilot. CP2 candidate pending actual Blender validation on the experimental branch.** Late Flavian Rome, nominally ca. 84 CE (an illustrative post-completion reconstruction; not an authenticated view of that specific year). The project begins at the Colosseum and eventually expands toward the historic Forum as a minimal-interface, lifelike guided exploration.

![Actual Blender Cycles wide context render](proof/wide-context.jpg)

![Actual Blender Cycles close exterior render](proof/east-approach.jpg)

This is two actual first-stage physical renders, not a reference photograph, UI mockup, or AI-generated concept image. It is **not yet lifelike**: the architecture remains diagrammatic, the paving pattern and ornamental profiles approximate, and the surrounding ancient city, statues, people, vegetation, awning and arena are not yet modeled. Third-order opening backgrounds still show through to sky because the complete interior is absent; the close camera crops the façade and the wide camera uses illustrative terrain outside the evidence-based paving. No real-time browser experience is claimed.

## Run

Python 3.10+ and Blender 4.3+; no third-party Python packages or network are required.

```sh
python geometry.py --variant cp1
blender -b --factory-startup -t 1 --python-exit-code 1 -P render_scene.py -- --variant cp1 --render --view east-approach --out out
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

## CP2 candidate (experimental, not selected)

The branch contains a prepared CP2 revision adding physical gallery silhouettes, curved vaults, calibrated generic CC0 travertine-derived material maps, distinctive capital relief and historically qualified terrace edge posts. The deterministic geometry test passes; actual Blender ray checks and matched CP1/CP2 render are pending. See [CP2-NOTES.md](CP2-NOTES.md). Use `--variant cp1` to reproduce the verified CP1 render rather than the pending CP2 variant.

## Direction

The first critical next step is to fit the façade against rights-verified, metric photographic/plan references, improve the openings and sculptural capitals, and test the same camera after applying rights-verified scanned PBR stone. Next build an explicitly selective, historically dated exterior route and connected lower ambulatories, furnishings/figures with clear provenance, then test multiple walking views before attempting real-time integration.

