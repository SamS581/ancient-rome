# CP2 — upper gallery, ornamental relief and calibrated material scale

This is a continuation of the late-Flavian exterior pilot, not a claim to a fully surveyed reconstruction.

## Source-informed additions

- The source-supported annular corridors continue through the third arcade. [Platner & Ashby's topographical account](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Amphitheatrum_Flavium.html) and the [Archaeological Park's lost-ambulatory investigation](https://colosseo.it/en/southern-ambulatories/) support the concept of concentric walls and vaulted passageways; two more interior orders now model actual volumetric arcades at the existing 5.8 m and 4.5 m offsets. Six curved barrel-vault approximations and a bounded interior support wall create physically shaded backgrounds. The vault profiles, wall offsets and elevation details are interpretive, not measured sections.
- Engaged Ionic order now has paired original model scrolls on all 80 second-order capitals. Upper Corinthian order and attic pilasters add 160 original model leaf/scroll reliefs. Inspiration from [The Met's Early Imperial Roman pilaster capital](https://www.metmuseum.org/art/collection/search/252548?searchField=All) and [architecture/order overview](https://www.metmuseum.org/essays/architecture-in-ancient-greece) illustrates period-appropriate leaves and volutes; no exact museum sculpture or photo copied. These are stylistic analogs with inferred proportions, not recovered original capitals.
- The [Platner/Ashby record](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Amphitheatrum_Flavium.html) documents surviving perimeter posts (cippi), and [University of Chicago's historical source discussion](https://penelope.uchicago.edu/~grout/Encyclopaedia_romana/romanurbs/colosseum.html) discusses the 80-vs-160 ambiguity. The model uses an **illustrative 80-post column-aligned arrangement** at the outer terrace edge, with inferred sizes/profiles. No ropes or unsupported mechanisms. The count is not a claim of settled scholarship.
- [Parco's statue collection](https://colosseo.it/en/opere/the-amphitheaters-statues/) describes the original statues as evidenced by coins and reliefs, but most are lost. No invented named statues are in CP2. Future models should be rights-cleared period analogs, transparently distinguished from identified originals.
- The clean travertine base is remodeled with 26,440 shallow-beveled ashlar front faces and physically closed backing. Rounded edges and precise courses remain procedural approximations; they no longer imply full-depth transparent mortar joints.

## Materials and licensing

CC0 maps from official [ambientCG Travertine001](https://ambientcg.com/view?id=Travertine001) and [Travertine005](https://ambientcg.com/view?id=Travertine005); see the [maker's CC0 license](https://docs.ambientcg.com/license/) and exact pinned archive/map hashes in `assets/materials.json`. Both source pages label their technique procedural, so neither is a scanned archaeological surface. Travertine001 supplies a restrained *color* contribution (its roughness/displacement are unsuitable for unpolished masonry). The rougher 005 supplies pore/roughness variation, remapped to illustrative matte stone. Maps use physical 1.2 m world-space repeat via triplanar projection. No site-material or ancient albedo measurements claimed.

Only the selected derived images (full 1024×1024 resolution) and hash ledger are embedded; `prepare_materials.py` can regenerate them from exact official archives. The durable project requires no network to render. No proprietary imagery used.

## Benchmark definition (pre-registered before CP2 rendering)

The CP1 wide-context raw render has conspicuous sky visible through third-tier openings. `evaluate_cp2.py` defines seven fixed small pixel patches at 640×480, based only on CP1 (not candidate renders). The next exact same-pose, same-exposure, same-sample comparison tests whether genuine interior geometry removes this visible-sky defect. Pixel brightness is descriptive, not ground-truth historical accuracy.

CP2 pure geometry validates 240 exterior arches, 480 inner arches, 40 attic windows, 6 annular vaults, 80/160 new capital reliefs, 80 illustrative cippi, 6,374 paving blocks, 26,440 bevelled ashlar fronts, 943,312 vertices and 1,546,248 triangles. CP1 variant regeneration is numerically identical to the original geometry. The matched actual rendered result is now verified. 

## Actual result and selection

The bounded Blender CPU run generated all 20 meshes with no validation
corrections. 480 actual scene rays passed (six groups of 80). Third-order
occlusion is now visible from the exact CP1 wide-context view with identical
render settings. All seven predeclared fixed samples darkened, with mean
encoded luminance declining from 0.79377 to 0.16639. This indicates that the
previous visible sky has been replaced by shaded volumetric surfaces, not
a measure of truth to the historical scene. The raw PNG, actual build audit
and numerical comparison are linked in README. Render duration 46.76s;
displayed Cycles peak 836.5 MiB on one CPU thread. The visual comparison
also exposes ongoing limitations: uniform finish, unpopulated and
topographically incomplete surroundings, low-sample noise, simple attic
decorations, and lack of a separately verified close-range CP2 view.
The candidate is selected as a physical depth improvement, not a
photorealistic deliverable.
