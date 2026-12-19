# Rail Atlas

**[Explore the live Rail Atlas website](https://rafidmorshedi.github.io/rail-atlas/)**

A static directory of nominal railway **rail** cross-sections (not wheel profiles). It is designed to be hosted by GitHub Pages and maintained through pull requests. No server, API key, npm packages or database service is required.

## Start locally

```bash
python3 scripts/validate.py
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. The index also works when opened directly from a local file; data is loaded from the bundled JavaScript.

## GitHub Pages

The GitHub repository is designed to publish from the default branch (main). In Settings → Pages → Build and deployment, choose GitHub Actions. The included workflow validates the dataset, regenerates the static output and deploys the `dist/` directory.

```bash
git clone https://github.com/rafidmorshedi/rail-atlas.git
cd rail-atlas
python3 scripts/validate.py
python3 scripts/build.py
```

## Contents

- `data/profiles.json`: manually curated canonical records; use this file for ongoing edits.
- `scripts/build.py`: deterministic polygon generation, shoelace area/centroid/second-moment integration, section moduli, CSV/JSON and DXF/SVG/ZIP exports; stdlib only.
- `scripts/seed.py`: historical manual transcription script (rerunning it replaces the canonical JSON). For ongoing updates edit data directly, not the seed.
- `dist/`: static frontend sources; the build generates the catalogue and reference downloads here. Generated files are deliberately excluded from version control.
- `scripts/validate.py`: schema and integrity checks.
- `CONTRIBUTING.md`: provenance, geometry validation and review policy.
- `RESEARCH.md`: scope, principal sources and next steps.

### Data quality

**Reference geometry only.** No nominal profile has been verified against an original, licensed, standards-exact coordinate file. The current 2D polygons include digitized vector and raster scale drawings as well as fallback schematic reconstructions from principal dimensions plus inferred transitions. Source page, method, calibration and validation are documented for digitized profiles. They are not measurements, toleranced engineering drawings, wheel–rail contact profiles or supplier CAD. Each downloadable geometry file and the site clearly labels its status. Section properties from publications are distinct from those calculated from the polygons; comparing them does not certify the contour. Source drawings are linked externally, not included or relicensed. Confirm permission and exact geometry before reuse in a production engineering workflow.

Published rail profile family is not the same as material grade, rail wear state, rail inclination or axle load. Preserve historical variants separately. Unknown fields remain null or absent. No axle loads are recorded.

## Regenerate

```bash
python3 scripts/validate.py
python3 scripts/build.py
```

Source code MIT license. Original reconstructed outline/data compilation offered under CC0 to the extent the compiler has rights; external sources retain their own licenses and should be consulted before redistribution or engineering use. See LICENSE and DATA-LICENSE.md.

## v0.2: usage and condition data

- Separate evidence register: `dist/usage.csv` and filterable network directory. Evidence records distinguish reported installations, specifications, family-level evidence and historical publications; they are not network-wide asset inventories.
- `data/conditions.json`: independent condition taxonomy, research links and measured-profile case references. `dist/conditions.json` is its static export.
- Wear explorer: synthetic crown and gauge-side removal on reference polygons; model vs model area, mass, centroid, Ixx/Iyy and elastic section moduli. CSV/DXF/JSON exports are explicitly synthetic. No inspection thresholds, wear limits, remaining life or fitness-for-service calculations.
- Specialized section families include grooved and block tram rails, construction and thick/full-web blanks, asymmetric tongue sections, checks, crane, light/industrial and conductor rails. Unmachined turnout stock does not define the longitudinally varying finished blade or crossing. Many newly catalogued profiles lack complete dimensions and/or nominal properties. These are **catalogue records**, not complete CAD records.
- Historical/legacy status indicates a historic name, design or source; not proof of obsolescence. Separate left/right moduli are retained where published.
- `scripts/expand_catalogue.py` was a one-time migration from v0.1 and is not used by the build. Edit canonical JSON directly.

## v0.3: calculated property coverage and original dataset acquisition

- 125 catalogue entries; 102 approximate full-section polygons, including 38 newly created principal-dimension schematics. 102 profiles have an available head elastic section modulus: 59 are published, 43 are calculated fallbacks.
- Catalogue cards, sortable table, comparison and downloads use the published value for each same-axis/same-fibre property where available, otherwise the calculated geometric value. "Calc." always means a value from a reference outline, never a certified property. Unknown values remain blank.
- In `dist/profiles.csv`, the bare property column is now the **effective** value; each property additionally has `_origin`, `_published` and `_calculated` columns. JSON preserves `properties`, `calculated`, `effective_properties` and `property_provenance`. This is a deliberate CSV semantics change from v0.2. Units have not changed.
- Principal-dimension models use schematic transitions; some are calibrated to nominal published area/mass to estimate head/foot depth. Matching area/mass in these models is not independent verification. Published properties are never overwritten. `scripts/extend_geometry.py` is a one-time v0.3 migration, not part of the build.
- `data/measurement-sources.json` lists original source archives, trace metadata, public-source availability, data rights and access status. The Manchester contact benchmark archive was retrieved and the original 495-point UIC60 railhead file inspected; it remains linked at source because an explicit redistribution licence was not found. The worn file is not in that ZIP. The archive is not a whole-section measurement and its field-measurement provenance was not independently established.
- Open coordinate traces can be loaded locally into the condition page viewer with either vertical-axis convention. It does not register or close railhead traces, compute whole-section properties, or upload files.
- See `PUBLIC-DATA.md` for the source-only research policy. No researchers or managers have been contacted.

## Published drawing and paper extracts

- 84 nominal contours extracted from the 2013 ArcelorMittal vector catalogue, plus 2 silhouettes traced from the Melbourne Tram Museum Bellcord 39; source page/scale and independent comparisons retained.
- `data/digitized-traces.json`: two UIC54 partial railhead traces (one reference, one plotted measured worn profile), 12 published fit coefficients, and three FRA specimen wear/head-area records. No whole-section properties inferred from these open traces.
- Reproducible research scripts: `scripts/digitize_catalogue.py` and `scripts/digitize_papers.py`; their source PDFs are linked but not included. These scripts have optional research dependencies; the normal static build remains Python standard-library only.
