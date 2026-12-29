# Context survey candidate — not integrated

CP2 remains an isolated nominal 84 CE architectural pilot. For the eventual
walk through its surrounding late-Flavian city, adopt ca. 95–96 CE as an
explicit approximate date convention: it permits the Domitianic Arch of
Titus and other monuments of the Flavian building program. Exact completion
of the monumental fountain is not certain: the Archaeological Park dates it
to that program, while Platner and Ashby report a traditional date of 96 CE.
Before integrating any contextual asset, reconcile the amphitheatre itself
with this convention. No claim is made to reproduce a particular documented
day. Later Hadrianic, Trajanic and Constantinian buildings must be omitted.

## Plan calibration

Download the exact public-domain-marked historical plan from its
[Wikimedia Commons file page](https://commons.wikimedia.org/wiki/File:Lanciani_1893%E2%80%931901_%E2%80%93_Foro_Romano,_Colosseo.jpg).
The file is a 1643 × 972 raster of Rodolfo Lanciani's circa 1893–1901 plan;
its full SHA-256 is pinned in the script. The
[Rome Metropolitan City atlas description](https://geoportale.cittametropolitanaroma.it/index.php/cartografia-storica/23)
describes the original atlas at 1:1000, with distinct colors for historical
periods. The cropped image contains the contemporary blue edge of the
Colosseum, and ancient mapped structures from multiple dates. It is not a
survey of the Flavian scene, and the right/lower part of the building is
cropped. The blue trace is used only to align the idealized 189 × 156 m
footprint to the sheet.

Run:
```bash
python context_anchor_fit.py reference/lanciani-forum-colosseum.jpg --out context-anchor-candidate.json
```

The script fixes the ellipse axes and fits center, scale, and rotation on
25 sampled points; the other 25 alternating trace points are reserved.
Median residuals are 0.823 px in training and 1.152 px in the reserved trace
(about 0.246 m when expressed in the fitted ellipse's nominal scale); maximum
reserved residual is 13.386 px. This residual measures fit to the selected
cartographic ink edge, **not** true geodetic accuracy. Source cartographic
distortion, approximate landmark picking, missing footprint portions and
historical reconstruction uncertainty are considerably larger unknowns.

| Landmark | Approximate local x/y (m) | Date gate |
|---|---:|---|
| Meta Sudans | -116.18, -54.12 | Late-Flavian candidate, exact date disputed; awaiting monument-specific reconstruction |
| Arch of Titus | -291.18, -58.07 | Domitianic monument; present-plan position is conditional and original decorations require separate evidence |
| Later Colossus base | -123.68, +27.90 | Exclude at proposed date: Hadrianic relocation |
| Temple of Venus and Roma | -220.37, -4.79 | Exclude: construction began 121 CE |
| Arch of Constantine | -103.42, -86.24 | Exclude: dedication 315 CE |

## Independent archaeological references and design constraints

- [Archaeological Park, Meta Sudans](https://colosseo.it/en/area/arch-of-constantine-and-meta-sudans/):
  the physical fountain's architecture should be reconstructed from the
  evidence of its recovered perimeter and documented historic remnant, rather
  than a fantasy fountain. Its original upper termination remains uncertain.
  [Platner & Ashby, 1929](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Meta_Sudans.html)
  report a traditional 96 CE association; use late-Flavian timeframe and
  avoid asserting a specific inauguration date.
- [Archaeological Park, Arch of Titus restoration](https://colosseo.it/en/restauri/arch-of-titus/):
  likely from early Domitianic rule after 81 CE. The present arch was heavily
  reconstructed in the nineteenth century. Preserve that distinction; do not
  reproduce a modern restoration inscription as the ancient original.
- [Archaeological Park, Ludus Magnus](https://colosseo.it/en/digital_exhibitions/spectacles-colosseum-arena/):
  established under Domitian. The atlas crop does not include the full
  eastern area. Its site geometry and original phase require independent
  alignment before implementation.
- [Archaeological Park, Temple of Venus and Roma](https://colosseo.it/en/marvels/temple-of-venus-and-roma/):
  monument begun 121 CE and construction involved moving the Colossus;
  neither the later temple nor relocated statue can appear in this snapshot.
- [Platner & Ashby on Baths of Titus](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Thermae_Titi.html):
  potentially relevant Oppian Hill context, but separately map levels and
  Flavian footprint; do not substitute the later Baths of Trajan.

No third-party geometry or protected imagery was included. The input plan is
public domain and referenced by link and exact hash; no need to commit its
large raster. The candidate numerical anchor manifest contains the selected
and reserved trace points and manual landmark picks. This is a planning
checkpoint only; no context geometry, render or walking route is selected.

## Small fountain geometry study (unselected)

[An archaeological study from Padova University Press](https://quaderninorensi.padovauniversitypress.it/system/files/papers/25_Cruccas.pdf#page=17)
reports the Flavian prototype's approximately 16 m round basin and 17 m central
height, citing excavation literature. Daira Nocera's 2018 University of
Pennsylvania dissertation, *Beyond the Emperor's Disgrace*, synthesizes
excavation accounts and gives 15.9 m and approximately 7 m for the central
element's diameter ([accessible author manuscript record](https://www.academia.edu/111804162/Beyond_The_Emperor_s_Disgrace_Reconstructing_The_Architectural_Topographical_And_Landscape_Design_Of_Domitian_s_Rome)).
These dimensions are literature-based approximations, not independently
measured here. The atlas basin graphic appears larger at the fitted scale;
do not force the retrospective cartographic outline to be a measured size.

The [Getty Museum's 1859 albumen photograph](https://www.getty.edu/art/collection/object/10959M)
and [Library of Congress 1890–1900 photochrom](https://www.loc.gov/pictures/item/2001700939/)
provide archival visual references for the remnant before demolition, not
for a complete ancient elevation or original colors. The photochrom is
colorized and unsuitable as a physical color target. Only links are retained.

`context_fountain.py` makes six independent closed metric solids: round
basin rim, bed, marble cylinder, taper, optional sphere and water annulus.
Profiles, water level, grade and sphere option are explicitly inferred.
Run after the anchor fitting step:

```bash
python context_fountain.py context-anchor-candidate.json --out context-fountain-candidate.json
```

Independent topology checks test paired directed edges, signed volumes,
finite nondegenerate geometry, nominal maximum diameter/height and separation
from the ideal Colosseum-plus-terrace ellipse. This is an isolated geometric
study, not a selected fountain, finished material, final context,
hydrodynamic simulation or view-validated reconstruction. No Blender scene
loads or renders were required for these checks. Exact tier profiles, local
ground levels, access paths, water flow, material appearance and ancient
urban context still need independent evidence and visual validation.

## CP3 context renderer candidate and date reconciliation

The corrected Arch of Titus map pick is the midpoint between visible pylon
centers (about 68.5,461 and 53,500.5 px), not the earlier north pylon pick.
Its resulting nominal local center is (-291.18,-58.07) m. This does not
prove its original late-Flavian position. [Platner and Ashby](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Arcus_Titi.html)
document a historical hypothesis of relocation in the Hadrianic period.
Width, height and depth from
[the archaeological publication on its reliefs](https://czasopisma.uni.lodz.pl/archaeo/article/download/17127/16745#page=2)
are 13.5, 15.4 and 4.75 m. The optional isolated massing in
`context_scene.py --arch` uses those sizes, approximate 5.4 × 8.3 m opening,
conditional location and an **inferred placeholder grade**. It is not
included in the context renderer or selected scene; this avoids presenting
uncertain placement, elevation or sculptural detail as fact.

The [Italian Ministry of Culture](https://cultura.gov.it/luogo/parco-archeologico-del-colosseo-meta-sudans)
identifies Flavian coin depictions dated 80–81 CE; the Archaeological Park
associates the fountain generally with the Flavian program, whereas later
tradition attributes it to Domitian. These sources preclude assigning a
certain inauguration date, but make ca. 95–96 CE a defensible approximate
contextual convention. The CP2 exterior geometry carries over unchanged
as a completed Flavian exterior, not as proven exact geometry of 96 CE.
No later Hadrianic/Trajanic/Constantinian monument is drawn. The source
[Capitoline authority on Ludus Magnus](https://www.sovraintendenzaroma.it/node/2335)
confirms its Domitianic foundation east of the Colosseum, but its later
alteration and incomplete phase-specific footprint merit separate evidence;
it is withheld for now, not represented by an arbitrary labeled box.

The Archaeological Park and [Zeggio & Pardini's excavation account](https://www.academia.edu/91283864/Sabina_Zeggio_Giacomo_Pardini_2007_Roma_Meta_Sudans_I_monumenti_Lo_scavo_La_storia_)
document the locally important intersection and ancient paved streets; the
specific Flavian paving arrangement, original elevations and routes are
not measured by our project. The new irregular bevelled stone cells use
solid geometry (not painted paving), with illustrative dark basalt-like
color and roughness. Their neighborhood, width and layout remain interpretive.
The earlier travertine terrace is kept physically separate and unaltered.
The provisional path spans 70.58 m from the existing terrace through the
fountain vicinity; it is not a surveyed route and no interactive walking
runtime is demonstrated.

Marble is an illustrative pale generic source based on the archaeological
description of marble facing. Official ambientCG Marble001 is CC0 and
procedural (not an archaeological scan or ancient albedo measurement).
The exact source archive/member and derived texture hashes are recorded in
`assets/context-materials.json`; only its compact derivative is embedded.
Texture repeat of ~1.2 m is a chosen illustrative scale, not supplied
measurement. Basalt and water shaders are original procedural physical
materials. Water is a shallow volume with transmission, IOR 1.333 and
small static bump; inferred flow, jets, fountain top and water color do
not constitute measured historic hydrodynamics.

The renderer provides an optional `--context` switch and the
`--compare-context` matched baseline (same camera, light, exposures,
samples; hide only added context material batches). Candidate routing,
water and ground geometry ray checks were defined before rendering.

## Actual verification and decision

The optional fountain/intersection scene was rendered in a bounded CPU
comparison with CP2 from the same virtual walking-height position and
identical settings. The actual context render shows a pale conical fountain,
real stone paving, and earlier exterior vaults. Its overly uniform marble
finish, visually simplified fountain profile, unresolved water flow, sparse
background, and low-sample image noise prevent a lifelike claim. It is
selected only as an explicitly inferred physical context foundation.
All 286 ground rays, 285 clear-path segments, 24 water-surface rays and
24 body rays passed in Blender, in addition to all 480 CP2 checks.
The 28 mesh batches required no validation correction. The eight context
material batches were hidden for a matched baseline; the disputed Arch
of Titus was not included in either image. The preserved raw renders were
generated before this selection and label the geometry as candidate in
the audit; this documentation records the visual selection decision.
