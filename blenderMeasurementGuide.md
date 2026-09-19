# Ondrick model: how to check measurements in Blender

Prepared for Jack · September 18, 2026 · Checked against the saved model using Blender 5.2.2 LTS.

**Start with the Blender file, not a screenshot or the website viewer.** The steps below let you inspect actual geometry. The expected numbers are checkpoints, not a substitute for comparing the model with your drawings.

## 1. Open the correct file

In Blender, choose **File → Open** and open:

```text
/Users/jackdemarinis/Documents/GitHub/ondrickRendering/output/ondrick-672-fuller.blend
```

The project folder is now **ondrickRendering**, without spaces. The old `Ondrick Rendering` path is outdated.

The website download at `website/public/downloads/ondrick-672-fuller.blend` is an identical copy as of this guide. Both files currently have SHA-256:

```text
406cf370f6f76a45a76f6a4c319e46ce3b87c86752fc3ef2557867f1648c1d44
```

If you already had Blender open before the edits, reopen this file. An older open session will not automatically reload changes saved on disk. To keep your review separate, use **File → Save As** and save a copy named `ondrickMeasurementReview.blend`.

Use the **scene selector in Blender’s top bar** to choose:

| Scene | Use |
|---|---|
| `Ondrick \| 672 Fuller Road` | Complete building, roof, interior and site |
| `interiorCutaway` | Roof-off interior review; linked to the same model objects |
| `Scene` | Original default scene; do not use for building checks |

**The cutaway is not an independent duplicate.** Editing its shared objects also changes the full building in that file. Viewing and measuring them is fine.

## 2. Set up a readable measurement view

1. Choose the **Layout** workspace and **Object Mode** in the viewport’s upper-left corner.
2. For interior plan checks, choose `interiorCutaway`.
3. Use **Solid** viewport shading—the solid sphere at the upper right—for fast inspection. Use **Material Preview** or **Rendered** when you want to inspect finishes instead.
4. Turn **Show Overlays** on in the viewport header. The presentation file may have overlays switched off.
5. Choose **View → Viewpoint → Top** in the viewport. With a number pad, **Numpad 7** is the shortcut. Use the menu on a MacBook without a number pad.
6. In the **Outliner**—the object list, normally at the upper right—search for the object you want, then select its actual object row. Clear the search when finished.
7. Move your pointer into the viewport and choose **View → Frame Selected** to zoom to the selection. **Numpad decimal** is the shortcut.

To isolate a selected object, use **View → Local View → Toggle Local View**. Repeat it to return. This is useful for the slab and individual walls. For a room measured between multiple walls, keep all relevant walls visible.

### Confirm the units before measuring

In the Properties editor, open **Scene Properties → Units**. The saved main scene currently has:

- **Unit System: Imperial**
- **Unit Scale: 1.000**
- **Length: Feet**

Leave Unit Scale at **1.000**. The geometry was already converted using **1 foot = 0.3048 metres**. Changing the scale again would make the readout misleading. You can use **Separate Units** for feet/inches display, or switch Length to Inches for wall thickness. These are display settings. [Blender manual: scene units](https://docs.blender.org/manual/en/latest/scene_layout/scene/properties.html)

## 3. First check: the overall building size

This is the easiest check and does not require placing a ruler.

1. In the full-building scene, search the Outliner for **`Footprint slab | 216 x 75 ft`**.
2. Select the object, move the pointer into the viewport, and press **N** to open the sidebar.
3. Open **Item → Transform** and read **Dimensions**.
4. Confirm **X = 216 ft** and **Y = 75 ft**.

Read the numeric fields rather than trusting the object’s name. Its current rotation is zero and Scale is 1 on all axes, so these dimensions directly represent the building’s length and depth. The footprint is **16,200 square feet**.

Do not type into Dimensions during review: that resizes the object. The slab’s Z dimension is its modeled thickness, not the building height; this guide does not establish that slab thickness as a documented construction dimension.

## 4. Measure between actual points or wall faces

1. Press **T** over the viewport if the left toolbar is hidden.
2. Select **Measure**, the ruler tool. Hover over icons to see their names.
3. Drag a ruler between the two features you want to check.
4. Drag each endpoint while holding **Control** to snap it to an edge or vertex. On a Mac, use the **Control** key for this tool.
5. For parallel wall faces, **Shift** while dragging enables thickness measurement.
6. Check both endpoints from a second view to ensure they landed on the intended surfaces.

The ruler measures the actual three-dimensional distance. Use endpoints at the same height for horizontal room widths; a diagonal between different heights gives a longer result. Rulers are hidden when another tool is active and return when Measure is selected. [Blender manual: Measure tool](https://docs.blender.org/manual/en/3.6/editors/3dview/toolbar/measure.html)

For **clear room dimensions**, measure between the plain inside wall faces—not between column edges, wall ribs, base trim, door frames or room labels. For a drawing dimension to a **wall centerline**, measure to that centerline rather than the wall face.

### Alternative: display an existing edge’s length

Select one mesh, press **Tab** for Edit Mode, choose edge selection, and select the edge. Open the **Viewport Overlays** popover and enable **Measurement → Edge Length**. Return to Object Mode with Tab afterward. If available, use Global transform space so object scale is included. The slab, tenant partitions and room-floor objects listed here have unit scale. [Blender manual: measurement overlays](https://docs.blender.org/manual/en/3.6/editors/3dview/display/overlays.html)

## 5. Main dimensions to verify

X runs along the 216-foot building length, Y across the 75-foot depth, and Z vertically. The main slab’s top is **Z = 0**. This is the project’s finished-floor reference, rather than a surveyed elevation.

| Check | Expected model value | How to inspect |
|---|---:|---|
| Building length | 216′-0″ | Slab Dimensions X |
| Building depth | 75′-0″ | Slab Dimensions Y |
| First tenant division | X = 72′-0″ centerline | `tenantWall72` |
| Second tenant division | X = 120′-0″ centerline | `tenantWall120` |
| Third tenant division | X = 168′-0″ centerline | `tenantWall168` |
| Three demising-wall thicknesses | 5″ each | Each tenant wall’s Dimensions X, or a snapped thickness ruler |
| Exterior roof eave | Z = 24′-0″ above main slab | Low edge of `Roof plane` or `Roof plane.001` |
| Exterior roof ridge | Z = 27′-1½″ above main slab | High edge of either roof plane |
| Roof rise over half-span | 3′-1½″ over 37′-6″ | Roof vertex coordinates; equivalent to 1:12 slope |
| Overhead doors | Five nominal 12′ × 14′ openings | Search ` OHD `; measure opening faces and head from the slab datum |

The five overhead-door objects are named `SW OHD 1` through `SW OHD 4`, and `NE OHD 1`, each with the suffix `| clear 12 x 14 ft`. A door panel’s bounding box is a useful cross-check; the opening itself is the dimension to compare with the drawing.

### Tenant widths are not clear interior widths

The plan allocation is **72′ + 48′ + 48′ + 48′ = 216′**. Those are the exterior-end/partition-centerline intervals used in this model.

With 5-inch exterior walls and centered 5-inch partitions, the calculated unobstructed wall-face widths are:

| Tenant | Plan allocation | Plain wall-face width in the model |
|---|---:|---:|
| 1 | 72′ | 71′-4½″ |
| 2 | 48′ | 47′-7″ |
| 3 | 48′ | 47′-7″ |
| 4 | 48′ | 47′-4½″ |

The corresponding plain inside-face depth is **74′-2″**. These calculated spans exclude projections such as columns, girts, finishes and enclosed rooms. Do not expect a clear floor-to-wall measurement to equal the centerline allocation.

### Exact centerlines and roof heights

Many model objects have origins at zero even though their mesh vertices are elsewhere. **Object Location X is not necessarily the wall’s centerline.**

For the partitions, average the two opposing X face coordinates:

- `tenantWall72`: X faces **71′-9½″** and **72′-2½″** → center **72′**.
- `tenantWall120`: X faces **119′-9½″** and **120′-2½″** → center **120′**.
- `tenantWall168`: X faces **167′-9½″** and **168′-2½″** → center **168′**.

To read a vertex coordinate, select the object, enter Edit Mode, switch to vertex selection, deselect everything, and select one vertex. Read its coordinates in **N → Item**. The listed slab, partition and roof-plane meshes are unrotated and unscaled; their geometry uses the building coordinate system.

For roof heights, read the exterior roof vertices’ Z coordinates. **Roof Dimensions Z is only the roof’s rise**, not its elevation above the floor. The interior roof liner is intentionally **1 inch below** the exterior roof; do not measure that liner as the exterior eave or ridge. Its clearance is illustrative.

## 6. Check the bathrooms and mechanical room carefully

Search these exact floor-object names and read **Dimensions X/Y** in Object Mode. Then independently measure between the surrounding wall faces. The floor objects were built to those modeled clear extents, including rear furring where present.

These values were remeasured from the current saved `.blend` while preparing this guide:

| Object | Current X × Y, decimal feet | Current X × Y, approximate feet/inches |
|---|---:|---:|
| `mechanicalRoomFloor` | 9.37500 × 9.37500 | 9′-4½″ × 9′-4½″ |
| `unit1BathroomFloor` | 8.27083 × 8.97757 | 8′-3¼″ × 8′-11.73″ |
| `unit2BathroomFloor` | 7.54167 × 8.27083 | 7′-6½″ × 8′-3¼″ |
| `unit3BathroomFloor` | 7.62500 × 8.27083 | 7′-7½″ × 8′-3¼″ |
| `unit4BathroomFloor` | 7.62500 × 8.27083 | 7′-7½″ × 8′-3¼″ |

**Known discrepancy to review:** the previous CAD extraction found room labels that disagree with the drawn wall geometry. The model follows that extracted geometry:

- Mechanical room is labeled nominally **10′ × 10′**, but modeled clear size is **9′-4½″ × 9′-4½″**.
- Tenant 1 bathroom is labeled **9′ × 7½′ / 60 SF**. Those labels conflict with each other and with the modeled wall-face dimensions above.
- Other bathroom labels show **8¼′ × 7½′ / 60 SF**, also differing from modeled geometry; 8¼ × 7½ itself equals 61.875 SF.

**This is an unresolved drawing interpretation, not proof that the model is correct.** Compare the original dimension extension lines and room outlines. If the printed dimensions are intended to control those clear wall faces, identify that discrepancy before accepting the model.

Use your original **`1241-1100 A1.2 PROPOSED FLOOR PLAN 9-15-26 (1).pdf`**, **`1241-1200 A2.1 ELEVATIONS 9-15-26.pdf`**, and **`1241-ARCH-CURRENT (1).dwg`** from the project folder. Check what each dimension actually references: outside face, inside face, centerline, rough opening or nominal room size. Avoid measuring pixels in a perspective render.

## 7. What you can and cannot validate against supplied dimensions

The model records CAD-derived wall locations/thicknesses, column plan profiles and fixture plan positions. In **Object Properties → Custom Properties**, many of these objects have **`cadHandle`** and **`dimensionStatus`** fields for tracing their source or stated assumption. Names and custom properties are labels; verify the mesh as well.

The following details remain **illustrative**, as previously authorized where dimensions were unavailable:

- Bathroom/mechanical wall heights of 10 feet and interior door heights around 7 feet.
- Full-height tenant-wall roof closure and the one-inch roof-liner clearance.
- Steel member sections, vertical column/rafter sizes, purlin/girt sizes and spacing, bracing and hardware details.
- Light mounting heights/output, fixture shapes/heights, colors and finishes.
- Parking/site presentation details without a supplied civil layout.

The 24-foot structural grid is a reference grid; do not assume every steel face is exactly on a grid line. Compare a column’s CAD profile and reference line, not merely the gap between steel faces.

A measurement matching this guide establishes agreement with the current model values. Agreement with the drawings requires the separate drawing comparison. The existing `output/interiorValidation.json` is an earlier automated check against the extracted CAD data; it is not an independent survey or certification.

## 8. Record anything that disagrees

For a useful review, record the sheet/reference, exact endpoints, Blender object name, measured value, expected drawing value, and a screenshot with the ruler visible. Round normal spot checks to a sensible drawing precision, such as 1/16 inch; tiny floating-point tails like 215.999999 feet should read as 216 feet. That rounding is not a construction tolerance.

| Check | Drawing value and reference | Blender measurement | Same endpoint convention? | Result / screenshot |
|---|---|---|---|---|
| Overall slab length/depth | | | | |
| Tenant partition centerlines | | | | |
| Partition thickness | | | | |
| Mechanical room clear size | | | | |
| Each bathroom clear size | | | | |
| Door openings | | | | |
| Roof eave/ridge | | | | |

If a number looks wrong, check units, scene, selection and snapping first. Do not resize the model just to make a label match. Keep the discrepancy visible so we can resolve the source and geometry together.
