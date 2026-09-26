# Plan differences & project notes

**Client options — September 26, 2026:** Both website options incorporate the client markup and corrected entrance elevation: remove the side canopy and supports; center a 27-foot front canopy over the entrance composition; extend upper color area 3 across the full 45′-4″ entrance frontage, from its left finish boundary to the corner, independently of canopy length. Option 1 pairs a forest green upper entrance with light gray main walls; option 2 reverses those colors. Both keep the lower entrance walls white. All displayed stills, tours, browser models and downloads are rebuilt for the selected option. Finish shades remain illustrative because manufacturer codes were not supplied. The original source model is preserved separately.

**Interior update — September 18, 2026:** The editable Blender model now includes all four tenant interiors, four bathrooms, the mechanical room, CAD column profiles, exposed steel framing, secondary members, and interior cameras. The `interiorCutaway` scene provides a roof-off review. See `output/interiorModelNotes.md` and `output/interiorValidation.json` for source geometry, measured room dimensions, conflicting room labels, and explicitly illustrative details. Steel-member sizing, undocumented heights and finishes are visualization details authorized by the user; this is not a structural or building-services design.

**672 Fuller Road, Chicopee, Massachusetts — base drawing review, September 17, 2026.**

The building follows the supplied architectural floor plan and elevations. The surrounding parking, landscaping and context are illustrative. The notes below describe the current model, replacing the earlier five-space parking and planting-island descriptions.

## What matches the architectural drawings

The current Blender scene was remeasured against sheets **A1.2 — Proposed Floor Plan** and **A2.1 — Elevations**, supplied in the September 15, 2026 PDF package, with the decoded DWG used as an additional geometry reference.

| Item | Current model |
| --- | --- |
| Building footprint | 216′ × 75′; 16,200 square feet |
| Tenant divisions | Four units: 72′, 48′, 48′ and 48′ wide; all 75′ deep |
| Eave height | 24′ above the finished floor |
| Roof ridge | 27′-1½″ above the finished floor; shallow 1:12 gable |
| Overhead doors | Five total, each 12′ wide × 14′ high: four on the long service facade and one on the opposite end facade |
| Architectural floor datum | 100′-0″; represented by model Z=0, not a surveyed site elevation |

The exterior includes the storefront and upper glazing, personnel doors, revised front canopy, vertical metal wall panels, standing-seam roof, gutters and downspouts. The client revisions preserve the documented footprint, roof and openings while changing the canopy and finishes. Interiors are modeled for visualization; this is not a structural or building-services model.

## Differences and illustrative choices

- **Parking and paving:** The rectangular paved area, parking along three outer edges, corner hatching, road entrance and three cars follow the requested overhead reference image. They are not taken from a verified civil plan. The earlier five-car row and planting island have been removed. Painted stalls do not establish an approved parking count or accessible-parking design.
- **Grass and trees:** Six spaced trees stand on a 490′ × 365′ rectangular grass base. This replaces the irregular parcel-shaped presentation surface. The rectangle is a display boundary, not the property line; species, tree positions and lawn extent are illustrative. Additional grass beyond the base provides the background in the stills and video. The interactive model shows the rectangular base in a daylight setting with a blue sky and soft clouds.
- **Road and surrounding buildings:** The road is simplified, and its visible segment ends at the grass rectangle. Approximate neighboring building masses have been omitted to keep the proposed building clear. These presentation choices do not describe actual road endpoints, demolition or neighboring conditions.
- **Building placement and terrain:** The building's site position and rotation are approximate. Ground is modeled as level; no verified civil site plan, boundary survey or grading contours were supplied. The rendering does not establish setbacks, drainage, utilities or fire-access compliance. Elevation names follow the architectural sheets and have not been reconciled with surveyed compass bearings.
- **Finishes and component details:** The light wall finish, roof and trim colors, glazing response, surface textures, panel profiles, seam spacing and small fixture details are visual interpretations rather than approved finish selections. Canopy appearance and connections are simplified where detailed sections were unavailable. Downspouts follow the approximately 45′-on-center drawing note; the final MBS layout was not supplied.

## Source clarifications

- **Project address:** 672 Fuller Road is the project location shown in the architectural title blocks and selected for this rendering. 22 Industry Road is the applicant's address.
- **Drawing alternatives:** The DWG contains overlapping storefront alternatives. The model uses the arrangement corresponding to the supplied A2.1 elevation instead of combining those alternatives.
- **Area:** The supplied architectural dimensions produce 16,200 square feet. The earlier June 4, 2026 planning agenda referred to 16,875 square feet; that earlier figure was not used to size the model.
- **Parcel reference:** Saved MassGIS assessor mapping identifies parcel 0181-00004. Its reported area is 2.5314 acres, while the downloaded polygon measures about 2.4993 acres. This reference is retained separately from the rectangular presentation lawn; neither the lawn nor assessor mapping substitutes for a boundary survey.
- **Client SketchUp file:** The supplied SketchUp file is an original client reference. Its geometry has not been independently imported and checked against this Blender model. It is not offered as an export of our work, and no converted SketchUp file is included.

## Reviewing and downloading the model

The three stills and their PDF downloads show the finished render appearance. The interactive viewer uses the current model geometry with simplified browser materials, so lighting, transparency and textures can differ from the stills. The Blender download contains the updated editable scene, including the rectangular grass base. Site layout, landscaping and finishes remain subject to confirmation through the project drawings and design team.
