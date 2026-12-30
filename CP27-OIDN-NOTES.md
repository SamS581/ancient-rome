# CP27 — verified standalone OIDN guided filtering of actual fixed scene

CP26 proved the available Blender compositor denoise output was an
RGB-exact no-op: no installed/linked native OIDN backend or Cycles
denoiser enum. Its 16-max raw remains genuine and separate.

Use the **official standalone Intel Open Image Denoise** CPU tool
(licensed Apache 2.0, [official documentation](https://www.openimagedenoise.org/documentation.html)).
Pinned [RenderKit v2.5.1 official release](https://github.com/RenderKit/oidn/releases/tag/v2.5.1)
Linux x86_64 archive from GitHub publisher, exactly 66,613,458 bytes,
publisher SHA256 `743c3e2aff8c220d5d70fe6cb970fb3d36f2702d2693c61d1d148e404cf37cd6`
verified before local extraction. Runtime and actual tiny synthetic
64×64 fixture log archived in provenance; the executable was validated
with CPU device, one thread, HDR+albedo+normal, high-quality RT,
256MB cap, and finite non-identical output. This is **not** an actual
Rome render yet; the runtime binary is not redistributed in this repo.

`--export-denoise-guides` in render_scene.py keeps original raw main
composite, actual linear 32-bit EXR beauty/albedo/normal output from
the same Cycles render, and exports the actual data as little-endian
bottom-up PFM with exact hashes and guide validity checks. Preserve
existing CP16 geometry, camera, prior physical checks and exact
640×480/exposure .65/sun28°/az65°/2.8/world.4 parameters, configured
16 maximum samples and one thread as CP26. No geometry or materials
changed, no generative restoration or arbitrary image enhancement.

Filter just the actual buffers with official OIDN, no fake normals,
albedo or guide generation:

```sh
oidnDenoise --device cpu --filter RT --hdr raw-linear.pfm \
 --alb albedo-linear.pfm --nrm normal-linear.pfm \
 --output oidn-filtered.pfm --threads 1 --quality high --maxmem 256
```

The two PFM inputs/outputs are actual linear HDR radiometric buffers.
Convert raw and filtered linear PFM separately with original Blender
AgX/exposure and display settings using `cp27_tonemap.py`. Before
using the results as identical-display matched comparison,
`verify_cp27.py` independently checks original actual raw PNG vs
roundtripped raw PFM: mean≤0.5 channel code and max≤3 (8-bit) for
possible dither rounding. If not passed, retain original actual and
explicitly label comparison of the raw roundtrip versus filtered as
same-conversion only, not original-PNG equivalence. Actual OIDN linear
output must be finite and non-identical; same predeclared CP26 image
patch high-pass/edge proxies evaluate detail preservation, not
ground-truth error or new geometry detail. Preserve raw and guide
files/hashes, filter log, exact results and render/physical audit.
No actual CP27 scene render yet.
