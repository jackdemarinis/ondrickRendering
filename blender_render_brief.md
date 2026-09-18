# Blender Rendering Brief for Ondricks at 672 Fuller Road in Chicopee Massachusetts

> **Current scope (September 17, 2026):** The user resolved the address to **672 Fuller Road** in the prior session. The original request below is retained for history; Industry Road is the applicant address and must not control site placement. The current user also requested removal of approximate neighboring buildings, correction of grass/pavement overlap, and a refined client presentation without changing documented building dimensions. See `assumptions_and_conflicts.md` and `output/validation_report.md` for current status.

> Source verification correction: both architectural PDF title blocks and the decoded DWG identify **672 Fuller Road, Chicopee, MA 01020** as the project address and **22 Industry Road, Chicopee, MA 01020** as the applicant's address. The earlier claim that these addresses appeared only in metadata was incorrect. This conflict is resolved: the user selected 672 Fuller Road. The original instructions below are retained as historical context; the current scene and client notes use Fuller Road.

Use the Blender MCP server to create a highly accurate, presentation-quality exterior rendering of the proposed Ondricks building at **22 Industry Rd, Chicopee, MA 01020, USA**. Treat this user-provided address as the governing location. Confirm its parcel and boundary before using it for imagery or site placement. Do not use a location inferred solely from file metadata. Work from the project files in this folder, especially:

- `1241-1100 A1.2 PROPOSED FLOOR PLAN 9-15-26 (1).pdf`
- `1241-1200 A2.1 ELEVATIONS 9-15-26.pdf`
- `1241-ARCH-CURRENT (1).dwg`
- `SketchUpModel.skp`

## Objective

Produce a photorealistic exterior visualization that puts geometric and site accuracy first, then material realism, lighting, landscaping, and camera composition. The final result must look like a credible photograph of the proposed building on its actual parcel, not a generic warehouse placed on an approximate lot.

## Non-negotiable dimensional requirements

Treat the DWG and SketchUp model as the primary geometry sources. Reconcile them against the PDFs before modeling. Do not scale from a screenshot or use visual approximation where an explicit drawing dimension exists.

- Overall building footprint: **216'-0" long x 75'-0" deep**, or 16,200 sf.
- Structural grid: nine 24'-0" bays along the 216-foot facade.
- Floor elevation: 100'-0".
- Roof eave elevation: 124'-0"; wall height is 24'-0" above the finished floor.
- Roof peak elevation: 127'-1 1/2". Model the shallow gable roof at the correct ridge height.
- Four tenant areas: Unit 1 is 72'-0" x 75'-0" (5,400 sf); Units 2, 3, and 4 are each 48'-0" x 75'-0" (3,600 sf each).
- Use standing-seam metal roofing and vertical metal wall panels. Include gutters and downspouts at approximately 45'-0" on center per the MBS layout note on A2.1; exact locations require that layout.
- Model the south-west facade with the 20-foot canopy and storefront composition; model the south-east facade with the 45'-4" tie-rod canopy, storefront, entry doors, and sloping-head clerestory glazing shown on A2.1. The earlier 64-foot canopy transcription was incorrect.
- Model the overhead doors at the documented 12'-0" wide x 14'-0" high size, along with the adjacent personnel doors. Keep the window at the documented 7'-0" wide x 6'-0" high size where shown.

If a discrepancy exists among the DWG, SketchUp model, and PDFs, preserve the source files, identify the conflict in a short `assumptions_and_conflicts.md` file, and use the most recently dated architectural PDF for visible exterior conditions unless the DWG contains a clearly more specific dimension.

## Required site research and parcel placement

1. Resolve the documented project address versus the user's requested location as described above. Verify the selected parcel and boundary through an authoritative local public GIS or assessor source before site placement. Do not dismiss the visible project-address field as historic metadata.
2. Find the parcel through the City of Chicopee GIS/Assessor or Massachusetts MassGIS parcel data. Record the parcel identifier, boundary-source URL, imagery date if available, and any uncertainty. Parcel GIS represents mapped boundaries; a survey controls precise boundary placement.
3. Use Google Earth (or Google Maps satellite imagery if Earth is unavailable) only for aerial imagery, surrounding context, access patterns, terrain cues, and camera framing. Capture and save a north-up aerial reference screenshot at a useful context scale.
4. Capture and save a separate screenshot or export of the authoritative parcel boundary. Google Earth parcel overlays alone are not a legal boundary source; do not label them as authoritative.
5. Align the imported building footprint to the parcel using documented orientation, driveway/road relationships, setbacks, and site-plan information. If the package lacks a survey or site plan, do not fabricate exact setbacks or utilities. Make conservative, visibly plausible assumptions and list each one in `assumptions_and_conflicts.md`.
6. Save the aerial image and parcel-boundary reference in `references/site/` with clear filenames and include their source URLs in a small `references/site/sources.md` file.

## Blender MCP workflow

1. Start by calling `get_addon_status` and `get_scene_info`.
2. Inspect the DWG and SketchUp sources. Import or convert them through a reliable workflow, preserving units in feet/inches. If conversion is required, validate the imported bounding dimensions against the values above before proceeding.
3. Build the scene in separate collections: `Building`, `Site`, `Context`, `Cameras`, `Lights`, and `References`. Name key objects descriptively.
4. Use the imported plan/elevation geometry as guides, then construct clean native Blender geometry for walls, roof, panels, glazing, canopies, overhead doors, gutters, downspouts, and storefront. Avoid texture-only stand-ins for elements that affect silhouette, scale, or shadows.
5. Apply physically plausible materials: standing-seam metal roof, vertical ribbed metal wall panel, realistic glazing, painted steel/storefront framing, concrete/asphalt, and modest site vegetation. Use proper shader nodes rather than viewport-only colors.
6. Google Maps identifies the address as Ondrick Materials & Recycling, a paving-contractor/industrial use. Design the site accordingly: provide a compact paved customer/staff parking area near the public-facing entrance, but preserve a wide, unobstructed service and delivery circulation zone. Do not fill the parcel with dense suburban-style parking or landscape islands that would conflict with industrial vehicle access.
7. Use the Google Maps aerial view to establish the actual curb cuts, pavement extents, road approach, building orientation, neighboring industrial activity, and the appropriate side of the building for parking. Model the observed pavement geometry first, then add only the parking stalls that fit within it. Include clean striping, drive aisles, practical wheel stops or curbs only where visible/appropriate, restrained site lighting, and accessible spaces only after their placement can be supported by the site geometry.
8. If the architectural package does not include a civil/site plan, do not claim an exact parking count, ADA layout, drainage design, fire access, or setback. Use a conservative plausible layout, keep it clearly subordinate to the building, and record the assumptions in `assumptions_and_conflicts.md`.
9. Match the real Chicopee industrial context from the aerial reference: terrain, road edges, curb/driveway conditions, seasonal vegetation, and neighboring massing should support the real setting without invented landmark buildings.
10. Set a believable daylight environment that matches the chosen reference imagery and season. Render at least one hero three-quarter view that shows both the architecture and the property relationship. Add orthographic or near-orthographic elevation checks if useful for validation.
11. After every significant geometry change, use `get_viewport_screenshot` and `get_scene_info` to verify the result. Before final rendering, compare the model against the plan and all four elevations for footprint, eave/ridge heights, openings, canopies, panel direction, and facade composition.

## Deliverables

- A saved Blender scene containing the complete, organized model.
- One high-resolution photorealistic hero rendering and two supporting exterior views that show the major facades and the building's placement on the parcel.
- `references/site/` containing the aerial screenshot and parcel-boundary reference.
- `references/site/sources.md` with source URLs and dates accessed.
- `assumptions_and_conflicts.md`, limited to facts that were unavailable or inconsistent in the supplied material.
- A final concise validation report listing the measured model footprint, wall/eave height, ridge elevation, unit widths, overhead-door sizes, and a statement of any unresolved site-placement uncertainty.

## Quality bar

Do not make up architectural details, dimensions, parcel lines, setbacks, or neighboring conditions and present them as facts. Prefer documented information, then explicit conservative assumptions. The building must remain dimensionally faithful even if a more dramatic image would result from distorting it. Keep the final imagery clean, physically plausible, and suitable for an architectural client review.
