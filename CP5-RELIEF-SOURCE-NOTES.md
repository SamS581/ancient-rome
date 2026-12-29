# Separate unselected source review for architectural detail

These references inform a future physical relief checkpoint. No source
image or drawing is embedded and the CP4 comparison geometry remains
unchanged.

The [Sir John Soane Museum's Codex Coner record, ground-storey capital and
entablature](https://collections.soane.org/ARC18596), describes a measured
early-sixteenth-century antiquarian drawing. Its observed design includes
three architrave fascias, no triglyph/metope pattern, round ovolo moldings,
and a reverse cyma beneath the capital's echinus. These source-identified
profiles are a strong alternative to generic applied classical ornament.
Precise fractions of the current modeled entablature height must still be
fitted rather than treated as original measurements.

The [second-storey comparison record](https://collections.soane.org/ARC18595)
notes that an unlabelled Coner cornice closely resembles the Colosseum's
Ionic level, but the depicted subsidiary architrave moldings are not
present in the Colosseum's actual example. The catalog itself therefore
warns against copying a generic drawing without correction.

The [third-storey Corinthian capital record](https://collections.soane.org/ARC18722)
describes two tiers of uncarved leaves, which conflicts with treating
generic carved acanthus as an authenticated replacement. A simplified
two-tier leaf mass is preferable as a candidate. The extant or recorded
surface might preserve later condition, and no claim is made that every
capital had exactly this appearance in the 90s CE.

The [top-storey entablature record](https://collections.soane.org/ARC18592)
identifies the slot passing through the cornice for original awning masts.
This is more direct evidence than a generic invented attic embellishment.
A future structural model should separate the source-supported corbels
and channels from uncertain awning layout and material. The shafts,
moldings, channels and blocks should be modeled as real three-dimensional
profiles; no fake shadow texture or unverified mast design.

The [New York Public Library collection record, Desgodets fourth-order
pilaster capital](https://old-digitalcollections.nypl.org/items/510d47e2-fef9-a3d9-e040-e00a18064a99)
identifies another measured architectural plate, published in 1682. It and
the related plates can help fit metric profile proportions after verifying
their exact images' reuse rights and measurement units; do not copy a
modern tracing or misattribute a restoration as Flavian.

## Stronger measured-period source obtained

The exact historical primary publication is Antoine Desgodetz,
*Les édifices antiques de Rome*, Paris, 1682. ETH-Bibliothek Zürich,
Rar 963, [DOI 10.3931/e-rara-3457](https://www.e-rara.ch/doi/10.3931/e-rara-3457),
explicit Public Domain Mark. The e-rara IIIF manifest request returned
503, so the current numerical model uses the accessible archived text
and explicitly described features, not a claim of digitized profile
coordinates. No institutional image is copied into the model.

- [Plate IV text, p.258](https://www.e-rara.ch/download/pdf/1070873.pdf#page=11)
  describes the lower diameter, body diameter held up to one third of
  height, socle and arch/column/entablature dimensions.
- [Plate V text, p.260](https://www.e-rara.ch/download/pdf/1070873.pdf#page=13)
  distinguishes two arch bands (not three), three vertical architrave
  bands, plain frieze, quarter-round beneath dentils, and inclined
  undersides of architectural mouldings except the arch imposts.
- [Plate VI text, p.262](https://www.e-rara.ch/download/pdf/1070873.pdf#page=15)
  and [VII text, p.264](https://www.e-rara.ch/download/pdf/1070873.pdf#page=17)
  specify the Ionic order dimensions, unornamented chamfered pedestal
  bases, only-blocked-out volutes, double quarter-round capital profile
  and differential fascia slopes.
- [Plate VIII text, p.266](https://www.e-rara.ch/download/pdf/1070873.pdf#page=19),
  [IX text, p.268](https://www.e-rara.ch/download/pdf/1070873.pdf#page=21)
  and [X text, p.270](https://www.e-rara.ch/download/pdf/1070873.pdf#page=23)
  specify third-order dimensions, Tuscan-type base near a third of the
  lower diameter, uncarved/blocked-out leaves and ornamental features,
  differing architrave slopes, and square modillions supporting the
  upper molding in place of a separate corona drip projection.
- [Plate III text, p.255](https://www.e-rara.ch/download/pdf/1070873.pdf#page=9)
  records the differing engaged-column projections between the lower
  two orders and the half-diameter third-order projection. The model
  uses a small inferred shaft-center shift on the lower two and zero
  offset on the third.
- [Plate II text, p.251](https://www.e-rara.ch/download/pdf/1070873.pdf#page=6)
  warns that actual moldings varied by position and Desgodetz's
  observation occurred after damage and burial. **Do not map his
  surviving elevation literally onto an authenticated 95 CE assembly.**

Use the historical French pied of approximately 0.32484 m with 12
pouces and 144 lignes, as tabulated in
[the Journal of the Oughtred Society's historical units table](https://osgalleries.org/journal/pdf_files/22.2/V22.2P46.pdf#page=7).
This conversion is an approximation to the standard Desgodetz used,
not an independent calibration of his ruler. The converted text
dimensions are recorded, rather than selectively pretending modern
survey agreement. A separate plate OCR description has an inconsistent
third-order diameter; the repeated textual diameter for the three
orders serves as the candidate local parameter, pending direct plate
verification.

| converted text dimension | lower | second | third |
|---|---:|---:|---:|
| Lower shaft diameter (m) | 0.88654 | 0.88654 | 0.88654 |
| Arch width (m) | 4.41241 | 4.41241 | 4.42143 |
| Arch height (m) | 7.28860 | 6.61862 | 6.60508 |
| Historical entablature height (m) | 1.99641 | 2.01672 | 2.00995 |
| Column + base + capital height (m) | 8.45261 | 7.84128 | 7.79616 |
| Pedestal height (m) | 1.04220 | 2.11823 | 1.94904 |

The earlier source-based 4.20 m arch width, 7.05/6.45/6.40 m opening
heights and macro envelope are deliberately unchanged. The historical
measurements disagree modestly and the reconstructed grade and precise
profile heights remain unresolved. Use the reported lower shaft diameter
for the local curved-shaft trial and fit source-described section
types within the existing height envelope. Exact fractions of the
mouldings, dentil/modillion intervals, cap and base curves, joint widths
and second/third blocked-out sculptural profiles are explicit
illustrative parameters, not traced or measured original geometry.

## CP5 candidate implementation / isolated test

- Physically revolved higher-resolution shaft profiles (36 sides) with
  differentiated smooth curved sides and sharp end caps, first-order
  full lower-third diameter and source-informed cyma/echinus, second
  inverse-quarter-round type, third broad bell.
- Three different solid circumferential moulding profiles with actual
  sloped/corner-rounded section geometry, three fascia beams and a plain
  frieze rather than an invented triglyph/metope pattern. First-order
  dentils and third-order square modillions are geometry with inferred
  spacing, not a painted shadow effect.
- Two physically raised lower-arcade fascia bands and short impost
  profiles remain outside the original aperture.
- The second-order capitals retain a blocked-out volute mass rather than
  deep stylized scroll engraving. The third-order broad two-tier leaf
  mass is simpler, consistent with surviving historical descriptions.
  Attic decoration is retained from CP2 pending an independent fit.
- The beveled ashlar's closed backing stays intact while the near-face
  seams use a more restrained inferred millimeter-scale join and bevel
  variation. This reduces the conspicuously overdrawn coarse dark
  joints in the earlier near image; actual seam width is not measured.

The isolated finite/index and paired-edge profile test created 10,190
vertices and 20,184 triangles, all 19,995 undirected edges paired across
nine batches. The full-scene build and actual geometry ray checks/render have now completed. CP5 is selected as a near-architecture physical refinement; CP4 surface trial remains separately unselected.

Predeclared actual comparison: the same stone-terrace-detail camera and
raw 640 × 480 8-sample low-angle sunlight settings as the already
preserved CP3 baseline in the CP4 candidate. New geometry should retain
the unmodified CP3 materials for this comparison. Stronger lighting
or higher resolution can be separately evaluated with a newly rendered
matched baseline; do not compare mismatched settings.

```sh
blender -b -noaudio --factory-startup -t 1 --python-exit-code 1 \
  -P render_scene.py -- --variant cp5 --context --render \
  --view stone-terrace-detail --out out/cp5 --width 640 --height 480 \
  --samples 8 --threads 1 --sun-elevation 32 --sun-azimuth -105 \
  --exposure -.65 --sun-energy 2.8 --world-strength .31
```

Raw CP3 benchmark source:
[verified CP4 candidate baseline](https://github.com/SamS581/ancient-rome/blob/3987a25baad8defd0e9fdfa6946ed3f5da893d60/proof/cp4-candidate/stone-terrace-detail-cp3.png).
The absence of OIDN in the current reset Blender binary and the low-sample
noise remain limitations. No photo-error or lifelike claim.

## Actual selection result

The exact prior raw CP3 near-view baseline (SHA-256
`7017a04c3cc724674ab0edc1cb28ebdab2c44533e763f3d3ffe025600a208a6b`)
was reused from its verified CP4 experiment; no need to render it again.
The CP5 raw candidate's camera/lighting/sampling audit is an exact match
to that baseline. All 35 Blender batches validated with zero corrections;
architecture 1,143,160 vertices and 1,949,500 triangles; CP3 context
adds 76,448 vertices and 137,232 triangles. All 480 original facade
rays and 619 context ground/path/body/water rays still pass.

The actual near view visibly replaces the pronounced black grid of
coarse ashlar joins with narrower joints, gives the ground shaft a
smoother round silhouette, and introduces real raised arch fascia and
impost/entablature profiles. This is a meaningful physical improvement
consistent with the documented profile descriptions, not a numerical
claim of historical image accuracy. CP5 is selected as the preferred
architecture option. The remaining upper-order forms have not been
separately visually assessed, their precise shapes/spacing are inferred,
and no interactive or lifelike claim is made. Eight-sample un-denoised
noise, uniform stone finish, empty context and limited current view
coverage remain conspicuous. Build 14.25 s; raw render 36.31 s; displayed
Cycles peak 999.11 MiB, single CPU thread. The CP3 baseline and CP3
context remain reproducible as before.
