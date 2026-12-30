# CP26 — controlled raw / native denoise diagnostic (prepared)

CP24 and CP25 actual scene comparisons remain heavily dominated by
low-sample speckle, making historical layout and surface detail hard
to evaluate. Before adding further geometry or materials, test the
render quality limit using the exact selected CP16 annular eye-height
view, original geometry, materials, sample camera, sunlight, exposure,
640×480 resolution and light transport. CP22 optional bowl is
unaffected. Experimental CP23–25 are absent.

The original raw comparison image and settings are already archived
in CP16, hash cf50e9983cd55f10a7a36ceee5c2ed540a9ef4b849ed7d866b09ab5ed978feaa.
New actual render uses configured maximum 16 samples (adaptive sampling
still on), single CPU thread, and existing renderer-native
`--denoised-preview` compositor branch. The output main composite is
raw Cycles image, separate file output is the denoised preview using
Cycles albedo and normal guide passes. No external image enhancement,
generative restoration or invented photo information. Both actual
outputs are archived separately. The source scene geometry, camera,
material and lighting parameters are fixed; only sampling maximum
and supplementary render-pass denoise change. Exact visual comparison
is between same 16-sample raw and native denoise, and archived
8-sample raw is a lower-sample reference. No claim of measured
historical appearance or high-resolution photorealism.

Reproduce with the original CP16 flags and frozen settings:

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
 -P render_scene.py -- --variant cp5 --context --cp8-paving \
 --gatti-context --north-portal --source-annular --articulated-arcade \
 --render --view annular-north-eye --out out/cp26 --width 640 \
 --height 480 --samples 16 --threads 1 --sun-elevation 28 \
 --sun-azimuth 65 --exposure .65 --sun-energy 2.8 --world-strength .4 \
 --denoised-preview
```

All existing CP16 ground, clearance, underlying stone geometry and
camera checks still required. The 16 sample maximum plus same-render
guided denoise has no historical geometry claim. Study fixed flat
surface regions with predeclared high-pass residual proxy (which also
contains actual texture), and strong vertical stone edge location and
contrast for detail preservation; raw and preview remain primary
proof. 640×480 is the same prior raw resolution, not a claim that
the full experience is high resolution. No actual CP26 yet. If the
bounded full-frame test times out, do NOT claim completion; explicitly
redeclare a smaller preliminary diagnostic rather than equating it.

## Actual diagnostic and native compositor failure
Actual fixed 16-max raw and separate output finished within cap;
raw render 85.75 seconds. All old CP16 geometry and camera checks
passed unchanged. The three fixed region high-pass proxies decreased
from 0.1124→0.0803, 0.1062→0.0732, and 0.1211→0.0979
respectively, about 19–31% lower; these are texture/noise residual
proxies and not pure photon noise or photographic error.

**The native compositor denoiser failed silently.** Both PNG files
exist, but every decoded RGB channel is exactly identical (921,600
values, MAE zero). Different file hashes reflect PNG metadata or
encoding, not denoised visual content. The zero edge shifts and
unit ratios therefore cannot be evidence of successful denoising.
Lightweight capability inspection found enabled guide sockets and
node inputs but no available Cycles denoiser enum or linked/installed
OpenImageDenoise library. Preserve both actual outputs, naming the
second a pass-through, with the explicit failure diagnostic. No
geometry, material or scene default changes selected. A separate
real official OIDN CPU pipeline is a possible later controlled
experiment only with actual exported linear raw+guide buffers.
