# ondrick-rendering

An architectural visualization job, not a typical web app. The deliverable is a
photorealistic exterior rendering of a proposed four-tenant industrial building
at **672 Fuller Road, Chicopee, MA**, produced in Blender from a supplied
architectural package — plus a small password-gated one-page site that presents
the result to the client.

Prepared for Sage Engineering & Contracting. The end client is Ondrick
Materials & Recycling.

> **Note on scope:** this repo contains both source assets and application code.
> An earlier reading of it as "assets only" was wrong — see
> [Open questions](#open-questions).

## Stack

| Layer | What's here | Standard? |
|---|---|---|
| Geometry / render | Python 3 driving Blender's `bpy`, via the Blender MCP server | Yes — Python tooling |
| Presentation site | Node 24, plain ES modules, `esbuild`, `three` | **No** — standard is Python/FastAPI |
| Site styling | Own dark stylesheet, `website/src/style.css` | **No** — does not use `shared/theme.css` |
| Deploy | Railway, root `Dockerfile`, healthcheck `/health` | Yes |

The divergences are deliberate-by-history, not by design. See
[Standards divergence](#standards-divergence).

## Source assets

Four client-supplied files live at the repo root. **Do not modify, rename or
convert them** — they are the source material, and the whole package's
credibility rests on their being untouched originals.

| File | Size | What it is | Authority |
|---|---|---|---|
| `1241-1100 A1.2 PROPOSED FLOOR PLAN 9-15-26 (1).pdf` | 92 KB | Proposed floor plan, dated 2026-09-15 | **Authoritative** for plan dimensions and unit divisions |
| `1241-1200 A2.1 ELEVATIONS 9-15-26.pdf` | 120 KB | Exterior elevations, dated 2026-09-15 | **Authoritative** for visible exterior conditions |
| `1241-ARCH-CURRENT (1).dwg` | 5.2 MB | Current architectural CAD | Secondary. Used for 2D guide geometry; contains overlapping storefront alternatives |
| `SketchUpModel.skp` | 7.6 MB | Client's own SketchUp model | **Reference only — never imported or validated.** No supported importer was available |

The ordering rule, from the brief: where the DWG, the SketchUp model and the
PDFs disagree, the most recently dated architectural PDF controls visible
exterior conditions, unless the DWG carries a clearly more specific dimension.
Every conflict that was actually hit is written down in
[`assumptions_and_conflicts.md`](assumptions_and_conflicts.md), which is also
rendered into the client site at build time.

One conflict is already resolved and worth knowing before you read the brief:
**672 Fuller Road** is the project address, **22 Industry Road** is the
applicant's address. The body of `blender_render_brief.md` still says Industry
Road; its header note supersedes that, and the model uses Fuller Road.

### The controlling dimensions

These are asserted in `scripts/validate_model.py` and must not drift:

- Footprint **216'-0" x 75'-0"** = 16,200 sf, nine 24'-0" bays
- Eave **24'-0"** above finished floor; ridge **27'-1 1/2"**; shallow 1:12 gable
- Floor datum **100'-0"** (model Z=0 — an architectural datum, not a surveyed elevation)
- Four units: **72'**, **48'**, **48'**, **48'** wide, all 75' deep
- Five overhead doors, each **12'-0" w x 14'-0" h**

## Documents

- [`blender_render_brief.md`](blender_render_brief.md) — the governing brief:
  objective, dimensional requirements, required parcel research, the Blender MCP
  workflow, deliverables and the quality bar. Read this first.
- [`assumptions_and_conflicts.md`](assumptions_and_conflicts.md) — what matches
  the drawings, what is illustrative, and what could not be resolved from the
  supplied material. This is a client-facing document; it is published on the
  presentation site.

## The render pipeline

Geometry is **constructed natively in Blender from documented dimensions** — it
is not converted from the DWG or the SKP. The DWG contributes decoded 2D
polylines used as alignment guides; the SketchUp model contributes nothing.
That is the single most important thing to understand about this project.

Scripts in `scripts/` are run inside Blender, in roughly this order:

| Stage | Script | Does |
|---|---|---|
| Prep | `extract_cad.py` | Decoded-DWG JSON to 2D guide polylines in feet, per region (plan, SW, SE, NE) |
| Prep | `plot_parcel.py` | MassGIS parcel 0181-00004 to a local site transform and boundary plot |
| Build | `build_building.py` | Walls, openings, ribs, roof, canopies, storefront — boxes and beams from feet dimensions |
| Build | `build_site.py` | Ground, parcel surface, context |
| Look | `refine_render.py` | Hosek/Wilkie sky, sun angle, exposure |
| Revise | `finalize_presentation.py`, `presentation_cleanup.py` | Visual QA corrections after review renders |
| Revise | `rectangular_presentation_ground.py` | Replaces the parcel-shaped lawn with a 490' x 365' rectangle |
| Revise | `reference_parking.py`, `upgrade_parking.py` | Perimeter parking, striping, six trees, vehicles |
| Check | `validate_model.py` | Re-measures the scene and **asserts** the controlling dimensions; writes `output/model-measurements.json` |
| Render | `render_presentation.py` | Three client stills at 128 samples; saves `output/ondrick-672-fuller.blend` |
| Deliver | `build_download_pdfs.py` | Stills to three landscape A3 PDFs |
| Deliver | `export_web_scene.py` | Merges evaluated geometry by material, simplifies shaders, exports `ondrick.glb` |
| Deliver | `render_web_tour.py`, `finish_web_media.py` | 240 frames at 24 fps, plus a generated soundtrack, encoded to H.264/AAC |
| Utility | `restore_helpers.py` | Re-execs the helper functions from `build_building.py` into a live session |
| Utility | `inspect_web_scene.py` | Dumps collection, mesh, vertex, camera and material counts |

`render_presentation.py --preview` renders at 45% and 24 samples for a fast
check. It prefers Metal GPU and falls back to CPU; `--cpu` forces CPU.

### Before you can run any of it

Two things will stop you cold, and both are known:

1. **Stale absolute paths.** Ten scripts hardcode
   `/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering`, which is where
   this repo used to live. It is now a submodule at
   `webmaster/sites/ondrick-rendering`. Those scripts will not run until the
   path is fixed — ideally by deriving it, as `export_web_scene.py`,
   `render_web_tour.py`, `build_download_pdfs.py`, `finish_web_media.py` and
   `rectangular_presentation_ground.py` already do with
   `Path(__file__).resolve().parents[1]`.

   ```sh
   grep -ln "Documents/GitHub/Ondrick Rendering" scripts/*.py
   ```

2. **Missing inputs.** `references/` and `output/` are gitignored and absent
   from a fresh clone. The build scripts read
   `references/cad/architectural-guides-feet.json`,
   `references/site/site-transform.json`,
   `references/site/672-fuller-parcel.json` and `references/vehicles/*.glb`.
   The decoded DWG JSON that `extract_cad.py` itself consumes
   (`references/cad/1241-architecture.json`) is not in the repo either.

   **The scene is therefore not reproducible from a clean checkout.** What
   survives is the saved result: `website/public/downloads/ondrick-672-fuller.blend`
   is the finished, editable scene, and it is tracked. Pick up from there.

### Producing a render from here

```sh
# 1. Get the finished scene
open website/public/downloads/ondrick-672-fuller.blend

# 2. Fix the ROOT path in whichever scripts you need, then from Blender's
#    scripting workspace or headless:
blender website/public/downloads/ondrick-672-fuller.blend \
  --background --python scripts/validate_model.py

# 3. Render (drop --preview for the full 128-sample client pass)
blender website/public/downloads/ondrick-672-fuller.blend \
  --background --python scripts/render_presentation.py -- --preview
```

Run `validate_model.py` before and after any geometry change. Its assertions are
the contract with the drawings; if one fails, the model has drifted and the
render is not deliverable.

## The presentation site

`website/` is a single password-gated page: Sage branding, three Blender stills,
a ten-second camera-move video, an orbitable GLB of the model, the project notes
rendered from `assumptions_and_conflicts.md`, and four downloads.

```sh
cd website
npm ci
npm run build
npm start        # http://127.0.0.1:4173
npm test         # auth, sessions, origin checks, rate limits, range requests
```

On first start a random password is written to `.local-password` with
owner-only permissions. Override with `SITE_PASSWORD`.

`server.mjs` is 77 lines of `node:http` with no framework. Everything except the
sign-in screen, logo, stylesheet and favicon requires a valid session — images,
video, model and downloads included. Sessions are server-side, cookies are
HttpOnly/SameSite=Strict, sign-in attempts are rate-limited per IP, and the
password is held only as a scrypt hash.

**Single instance only.** Sessions and rate-limit counters live in process
memory; a second replica would silently break both. `railway.json` pins
`numReplicas: 1` — leave it there.

Generated media is committed under `website/public/media/` and
`website/public/downloads/` on purpose, so deploying needs neither Blender nor
`output/`. The GLB is 15.8 MB, which is the site's dominant cost; the build
pre-compresses it with Brotli.

### Deploy

Railway, from the repository root — **not** `/website`. The root `Dockerfile`
builds `website/` in a Node 24 Alpine stage and ships only `dist/` and
`server.mjs`. Required service variables:

| Variable | Value |
|---|---|
| `SITE_PASSWORD` | 12+ characters |
| `APP_ORIGIN` | Exact `https://` origin, no trailing slash |

`NODE_ENV=production` is baked into the image; Railway supplies `PORT`. Leave
`HOST` unset and `TRUST_PROXY` off unless a trusted proxy is replacing
`X-Forwarded-For`. Healthcheck path is `/health`. `website/README.md` has the
longer deployment walkthrough.

Never commit the production password, and never serve `dist/` from a separate
static host or CDN — that would route around the entire auth gate.

## Standards divergence

Measured against the house standards (`~/.claude/CLAUDE.md`):

- **Backend is Node, not Python/FastAPI.** Unlike `dash` and `inventory`, this
  one is a deliberate outlier rather than a migration candidate: `three` needs
  no server-side counterpart, the server is 77 lines, and the auth model is
  intentionally tiny and self-contained. Porting it would cost more than it
  returns. If it is ever ported, this note becomes a `MIGRATION.md`.
- **Does not use `shared/theme.css`.** It is deliberately Sage-branded for a
  client, not Jack-branded, so the shared palette would be wrong here. This is
  worth an explicit exemption in the standards rather than silent drift.
- **Layout is `website/` + `scripts/`**, not `app/` + `static/`. Reasonable —
  `scripts/` here is a render pipeline, not operational scripts.

## Open questions

Flagged for Jack, not resolved here.

1. **What should `ondrick.jackdemarinis.com` actually serve?** The hub's domain
   map points that subdomain at this repo, and — contrary to an earlier
   assumption — there *is* a deployable site here. But it is a
   password-gated client deliverable for Sage, branded for Sage, with no public
   surface beyond a sign-in box. Options: leave it as the client's private
   review link; move it to a Sage-owned domain and drop the subdomain; or keep
   the subdomain and add a small public case-study page. Needs a decision.
2. **Do the source assets belong in Git?** The `.dwg` and `.skp` total 13 MB and
   are tracked, while `.gitignore` now excludes their extensions — so they
   persist only because they were committed before that rule. That is an
   unstable arrangement. Either make the exception explicit or move them to LFS.
3. **Should the pipeline be made reproducible?** Restoring `references/` (or
   regenerating it) would make the scene rebuildable from source rather than
   only editable from the saved `.blend`. Related: fixing the ten stale ROOT
   paths.
4. **C++ geometry tooling.** The old webMaster standards named this project as the strongest
   C++ candidate in the stack. [`PROPOSAL.md`](PROPOSAL.md) works that through
   and reaches a qualified answer — read it before green-lighting anything.
