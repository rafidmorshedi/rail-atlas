# Contributing

1. Check whether the profile is already recorded. Use stable unique slugs; keep legacy names in aliases, including historical variants that need separate records.
2. Add or amend a JSON record in data/profiles.json. Use mm for dimensions, kg/m for nominal mass, cm² for area, cm⁴ for centroidal moments, cm³ for moduli. Distinguish head, foot and lateral fibres. Use `z_reported` when fibre is not identified; leave missing fields absent rather than guessing.
3. For every fact include the original publisher, URL, exact table/drawing/page and roles. Preserve edition and track-use context. Prefer public operator specifications, standards obtained legitimately, manufacturer sheets, official historical manuals and peer-reviewed work.
4. For an original coordinate/CAD submission, confirm permission to redistribute, origin and coordinate system. Save explicit closed-boundary points in `geometry_points` (CCW, x mm transverse, y mm above foot; without repeated first point). Include source license, method, revision and independent discrepancy report. The builder can distinguish imported points from reconstructed models; do not mark a model exact simply because area or inertia is close. Before any future publication of exact geometry, update the UI status and download labels and require review of rights, points, radii, tolerances and dimensional/property checks.
5. Record operator/network usage with a cited specification or publication, context and evidence strength. Family-level evidence cannot prove a radius or legacy variant. Only record axle/wheel types when a source states the pairing. Do not infer loads.
6. Run `python3 scripts/validate.py && python3 scripts/build.py`. Review dimensions, source and model properties, inspect profile diagram, confirm links and export integrity. Document any discrepancies or uncertainty. Propose changes via a pull request.

Release review checklist:
- Source rights and citation verified, no copyrighted drawings copied.
- Unit conversions and revision distinctions checked.
- Closed boundary, no self-intersections, axes and scale checked.
- Independent property check (area, centroid, both I and all extreme-fibre moduli).
- Operator evidence is scoped and dated.
- New geometry given a truthful fidelity classification.

### Worn profiles and condition measurements

Do not add worn profiles to nominal `profiles.json`. Submit a new condition measurement record with a stable measurement ID, parent nominal designation (or unknown), measurement date, location/track context where publishable, instrument/method, exact coordinate datum and orientation, units, rail inclination (if known), sampling and uncertainty, measured outline scope (head-only vs full section), source/locator, explicit redistribution license and original file checksum. Preserve raw points and transformation history separately from derived or fitted coordinates. A synthetic polygon is not a measurement. Do not estimate crack depth, operational fitness, wear limits or remaining service life from a visual shape. For defects, use source-linked inspection metadata; hide or redact sensitive operational location information if necessary.
