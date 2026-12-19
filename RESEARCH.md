# Research notes — initial release, 19 December 2026

## Scope and sources

Initial catalogue covers flat-bottom transport rail (including legacy sections) and a bullhead section, with eight regional standard families represented. All are nominal rail sections. The initial scope excludes wheels, grooved tram rails, guard/check rails, switches and crane rails; extend as separate families rather than fitting them into the symmetric flat-bottom model.

Primary starting corpus: ArcelorMittal General Rail Catalogue (2013), pages 6–33, individual dimensioned drawings and sectional property tables. Additional facts from British Steel 2026 profile table, voestalpine archived section programme and technical sheets, JFE JIS ordinary rail data and drawings, Indian Railways IRS Track Manual 2024 and Permanent Way Manual, UGL Regional Linx CRN CM 221 modern rail properties, Bemo Rail dimensional table; South African manual as usage evidence. Additional consistency checks against published studies (Buildings 2023, TU Delft thesis). The complete source URLs and page references are retained in the canonical records.

Operator evidence: Metrolinx rail specification (115RE/136RE family only), ARTC ETS-01-00, Indian Railways manuals, ProRail rail and steel-grade application sheet, Deutsche Bahn textbook extract, South African historical maintenance manual, Japan Railway & Transport Review (rail weight families; exact JIS variant not always established). No claim of complete operator coverage.

## Geometry research

Public engineering drawings often list envelope dimensions, radii and transitions but not a full coordinate set. Many openly visible documents retain copyright and are not automatically open-data files. Link rather than redistribute them. No authenticated standards-exact original CAD was located and independently verified during the initial research pass. CAD directory search did find registration-gated CAD files, community diagrams (e.g. public-domain Wikimedia UIC 60 / 60E1 SVG images) and railhead contact simulation coordinate files, but these are not necessarily full, calibrated cross-section definitions; do not treat them as exact rail sections without checking their source, licensing, orientation, and completeness.

All downloadable contours in v0.1 are approximate parametric reconstructions. For a production-grade geometry library, prioritize nominal 60E1/60E2, 54E1, AS60/AS50, IRS52, 115RE and 136RE; reconstruct full arc and tangent definitions from authorized drawings, or import original vendor CAD with written redistribution permission. Preserve grade- and revision-dependent shape differences. Validate contour against independent dimensions and section properties, archive source/license metadata and report errors.

## Next research passes

- Obtain original CAD/DXF or analytically reconstruct the exact line/arc chain with all radii, points of tangency and datum coordinates for each standard revision. Digitize original drawings only with permission and calibrated error reporting.
- Add remaining EN 13674 family variants, AS41/AS53, additional Japanese and Chinese sections, GOST R75, additional African/Latin American rail sections, light rail and crane rail as separate profile families.
- Add published operator standard references for network, route, gauge, traction/freight/passenger application and documented wheel/axle pairing; keep axle loads excluded.
- Have rail engineers review OCR/manual transcription and ambiguous manufacturer dimensions before global public distribution.

This is an initial researched catalogue, not a comprehensive global inventory or independently audited engineering standard.

## v0.2 expansion

Principal additions: ArcelorMittal general catalogue, grooved and block tram sections (EN 14811), turnout and crossing sections (EN 13674-2/-3), crane, conductor and light-rail catalogues. The historical register includes the UK MOD's permanent-way manual, Network Rail annual return (2014), RISSB public-comment draft (explicitly draft), OneSteel section table, Melbourne Tram Museum Bellcord 39 and Indian Railways permanent-way records. Bane NOR testing specification, Finnish turnout specification, ARTC ETS-01-00, KiwiRail interoperability standard and KZN Rail project descriptions provide scoped usage evidence. Yarra Trams' 2020 track design standard names Ri57A/R10 for embedded track. Actual installation is not inferred from procurement or weight-class specification.

Condition research includes ARTC ETH-00-03 and ETG-01-03, FRA reference manual and Transportation Technology Center rail-flaw library, Auckland Metro RCF investigation, and Meghoe et al. (2019). External measured figures are linked, but no verified redistributable original field-point sets were secured. A future data contribution should require provenance, coordinate frame, license, measurement scope and uncertainty.

## v0.3 acquisition research

See `data/measurement-sources.json` (11 source records, checked December 2026) and `DATA-REQUEST.md`. Verified the contents of the CMCC Manchester benchmark ZIP: the 495 coordinate pairs in the UIC60 file are an open head trace; the worn file is absent. The 1998 Manchester benchmark paper separately states that measured x/y rail data were provided by ERRI and densified by AAR. The Huddersfield switch/crossing repository identifies original 56E1 and 60E1 input datasets, but direct access returned HTTP 403. Network Rail's 2012 VTAC guidance identifies exact measured worn BAN file names. Twente, Trafikverket, FRA/TTC and KiwiRail reports identify measured records, not confirmed raw releases. The Finnish Zenodo LiDAR data are open but not transverse rail-head profiles and have not been extracted. Dataset records explicitly differentiate these states.

The v0.3 calculation expansion is a dimensional reconstruction, not original measurements. Where head and foot depth were unknown, a mass/area-informed schematic was generated only with sufficient principal dimensions and a supported section family. Results are never treated as standards-exact. Property integration is tested against an analytical rectangle, reversed polygon orientation and translated coordinates.

## Drawing digitization and measured data extraction (19 Dec 2026)

- [2013 ArcelorMittal catalogue](https://rails.arcelormittal.com/ckeditor_assets/attachments/1154/general_rail_catalog_-_catalogo_general_carril_-arcelormittal.pdf): 84 continuous steel polygons extracted from PDF vector paths. 64 existing sections upgraded and 20 new records, calibrated uniformly by nominal height or printed scale; independent area comparisons to catalogue tables have median absolute difference 0.235%, maximum 2.52%. Some reported moduli disagree considerably; source observations and calculated values remain distinct.
- [Melbourne Tram Museum, Bellcord 39, page 4](https://hawthorntramdepot.org.au/downloads/bellcord/bc-039.pdf#page=4): thresholded BHP and RI57A silhouettes; independent horizontal and vertical calibration to printed foot width and height. Nominal mass differences of about 8% and 6%, respectively; source variant caveats are retained.
- [Meghoe et al., Fig. 7 and Table 1](https://ris.utwente.nl/ws/portalfiles/portal/117750470/Meghoe2019rail.pdf#page=11): new and measured worn UIC54 curves digitized as open plot-derived railhead coordinates, not underlying original measurements. Published empirical fit parameters transcribed.
- [FRA RR 22-36, Table 1](https://railroads.dot.gov/sites/fra.dot.gov/files/2022-11/Expansion%20Rail%20Flaw%20Library%20TTC.pdf#page=3): three specimen wear and head area data rows converted to metric; repeated W2 column heading noted. No unambiguous specimen contour inferred from overlapping plots.
- No direct outreach. No original PDFs or raw benchmark files are bundled.
