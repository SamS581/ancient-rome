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

## Actual controlled result (selected optional render QA workflow)
The exact fixed CP16 scene completed its 16-max raw render in 88.44s,
one CPU thread, same 640×480 camera/light/exposure and all old
physical gates unchanged. Actual linear HDR, albedo and signed
normal floats exported from the same Cycles render and passed the
finite/range/variation checks. All actual guide PFMs have been
archived losslessly as 14 SHA256-verified shards; reassemble in
numeric order according to the manifest and unzip, no rerender or
guessed guide required. Source EXR and corresponding actual PFM
hashes are preserved in the guide audit.

Official pinned 2.5.1 OIDN CPU high-quality RT filter completed in
1.219s at one thread. Its actual output is finite and differs at
all 921,600 RGB float channel values; unlike CP26's compositor
no-op, this is genuine filtered output. Filtered HDR is also archived
losslessly in five independently hashed shards. The actual raw
roundtrip AgX check passed: mean difference 0.452232 8-bit code,
maximum 2 code (predeclared ≤0.5 and ≤3). Compare same AgX
conversion of actual raw and actual filtered PFM.

Fixed surface high-frequency residuals reduce from 0.08024,
0.07314, 0.09783 to 0.00272, 0.00430, 0.00263 respectively. This
is an image-space noise/texture proxy, not photographic error or
a validation of fine mineral texture. Two independently predeclared
dominant stone edge x positions stay exactly 450.5 and 378.5px;
gradient ratios are approximately .962 and .897, so some contrast
is attenuated. The actual filtered image shows the underlying
modeled architecture much more clearly, but relatively simple
materials/geometry remain and denoising can suppress fine details.
No new physical reconstruction, improved historical accuracy,
or detail restoration claimed.

Selected only as optional render/QA workflow, not a new default
scene. The official binary is not embedded; follow the exact
provider digest and setup in runtime provenance. Raw remains the
scientific proof, filtered image a clearly labeled display
artifact. CP16 and CP22 geometry/default flags remain unchanged.
