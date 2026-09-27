# Sage / Ondrick presentation

Client presentation with two complete exterior finish options, retaken Blender stills, a ten-second preview tour for each option, and an exterior orbit viewer with walkthroughs of all four tenants.

## Local preview

Requires Node 24+.

```sh
cd website
npm ci
npm run build
npm start
```

Open http://127.0.0.1:4173. On first start a random local password is saved to `.local-password` with owner-only permissions. This file and `.env` are ignored by Git. Set `SITE_PASSWORD` to override it. Locking the page ends the current session; sessions expire after eight hours and all sessions end when the server restarts.

## Railway deployment from GitHub

1. Commit and push the website, including `website/public/media/`, `website/public/downloads/`, `website/package-lock.json`, the root `Dockerfile`, `.dockerignore`, and `assumptions_and_conflicts.md`. The `.gitignore` keeps secrets, dependencies, builds, raw rendering output and research assets out of new commits; it keeps all website assets available to Git. Previously tracked CAD/PDF/SketchUp files remain tracked.
2. In Railway, create a service from this GitHub repository. Leave **Root Directory** at the repository root (`/`), not `/website`. Railway detects the root `Dockerfile`; leave build/start overrides empty.
3. Generate a public domain under Networking. Set these service Variables before deploying:

   | Variable | Value |
   | --- | --- |
   | `SITE_PASSWORD` | Your client password, at least 12 characters |
   | `APP_ORIGIN` | Exact `https://` public domain, without a trailing slash |

   `NODE_ENV=production` is already set in the Docker image. Railway supplies `PORT`; the server binds to `0.0.0.0` in production. Leave `HOST` unset.
4. Set the deployment healthcheck path to `/health` and keep one replica. Deploy. Later pushes to the linked branch rebuild the site.

The local `website/.env` is deliberately ignored. Changing it affects local runs only; change `SITE_PASSWORD` in Railway Variables to change the live password. A redeploy/restart ends existing sessions.

The Docker build installs the locked dependencies once and builds rendered assets and page code in independent stages. Code or server changes can reuse the unchanged asset layer. The runtime contains only the server and finished assets. The Docker context is an explicit allowlist, excluding CAD sources, local frames, QA screenshots, dependencies and secrets. It needs neither Blender nor the `output/` and `references/` directories. No database or persistent volume is needed for this single-instance presentation.

Reference: [Railway Dockerfile builds](https://docs.railway.com/builds/dockerfiles), [service variables](https://docs.railway.com/variables), and [healthchecks](https://docs.railway.com/deployments/healthchecks).

## Other Docker hosting

Use a Node service or the included Dockerfile. A static-only host cannot provide this site's server-side protection. All project assets require a valid session, including direct requests for the images, movie, model and notes. Only the sign-in screen, brand logo, styles and favicon are public.

Set `NODE_ENV=production`, `SITE_PASSWORD` (12+ characters), and `APP_ORIGIN` to the exact HTTPS site origin without a trailing slash. Terminate HTTPS at the hosting platform or reverse proxy. The app listens on `PORT` (default 4173). `/health` is an unauthenticated health check. Enable `TRUST_PROXY=1` only when a trusted reverse proxy replaces `X-Forwarded-For`; otherwise leave it off. Authentication has per-IP attempt limits, HttpOnly/SameSite cookies, origin checks, and server-side sessions. Run one instance; multiple instances would need a shared session and rate-limit store or sticky routing.

Build the container from the repository root:

```sh
docker build -t sage-presentation .
docker run --env-file website/.env -p 4173:4173 sage-presentation
```

Do not expose `dist` through a separate unauthenticated static server or CDN. Do not commit the production password.

## Content and assets

- Interactive hero: Option 1 / Option 2 show their actual renderings; Custom recolors areas 3, 4 and 5 instantly using Blender-generated masks and neutral lighting. Click a wall or its labeled color swatch, then save a PNG. Custom colors affect this preview only. `scripts/renderColorPreview.py` rebuilds `public/media/colorPreview/` through Blender MCP from the revised scene; `src/colorPreview.js` handles browser compositing.
- Client revisions: `media/option1/` and `media/option2/` each contain five exterior stills, two interior stills, a ten-second tour, a complete browser model and navigation data. Both remove the side canopy and supports, shorten the front canopy to 27 feet, and use the corrected **full 45′-4″ entrance frontage** for area 3, independent of canopy ends. Area 5 is white. Option 1 has a forest green accent and light gray main walls; option 2 reverses those colors. The option selector switches all views, video, browser model and downloads together. Legacy asset paths alias the rebuilt option 1. Manufacturer finish codes were not provided.
- Entrance corner: `scripts/fixEntranceCorner.py` miters the two wall ends and replaces the crossed end ribs with one continuous L-shaped corner flashing. The client-option pipeline applies this before exports.
- Rebuilding: load `output/ondrick-672-fuller.blend` through Blender MCP, execute `scripts/buildClientOptions.py` and then `scripts/renderClientAssets.py` in the same Python namespace. Register `bpy.app.driver_namespace['runClientAssets']` as a Blender timer. Monitor `output/clientAssetsStatus.json`; when complete, run `python3 scripts/finishClientAssets.py` (PyMuPDF and FFmpeg required) and `npm run build` in `website/`. Separate `clientOption1.blend` / `clientOption2.blend` and three PDFs for each option are saved in `public/downloads/`. The source model is preserved.
- Branding: `public/media/sage-logo.svg` is a vector redraw of the original logo (https://www.sage-llc.com/sites/default/files/ninesixty_logo.jpg, kept locally as `references/sageLogoOriginal.jpg`), traced from that file. The tagline lettering uses Michroma (OFL) outlines, so the SVG needs no font. It is used in the header, footer and sign-in screen.
- Interior: each option contains its current interior WebP stills; `public/interiorModelNotes.md` records the documented/illustrative distinction. The downloadable Blender file includes the complete interior.
- Images: each `output/clientOptionN/` contains the retaken PNG masters; `public/media/optionN/` contains the corresponding WebP images.
- Notes: `../assumptions_and_conflicts.md` is rendered at build time, with current drawing checks, presentation differences and source limitations. Superseded parking descriptions are omitted; rebuild after updating the source.
- Model: `scripts/exportInteriorWeb.py` evaluates the existing scene, merges mesh geometry by material, and exports each option’s `public/media/optionN/ondrick.glb` when called by the client-option pipeline. It does not save or modify the Blender source. Procedural render materials are simplified for the browser; geometry and site layout come from the source scene. Glazing exports as clear transmissive glass, and panes are excluded from opaque contact-shadow and shadow-map passes so the exterior remains visible from inside. Hidden reference objects, cameras, and surrounding infinite ground are excluded. The page loads this model only on request and supports mouse, touch, keyboard and preset views. Inside, drag or use arrow keys to look, and use W/A/S/D or the on-screen arrows to walk. Native CAD camera positions, wall/door/column collision bounds, and tenant boundaries keep navigation inside each space. Switch tenant buttons to move between spaces; reset returns to the current viewpoint.
- Video: both ten-second tours are freshly rendered in Blender EEVEE at 1280×720 / 30 fps with 300 unique frames per option and reduced samples for quick review. Camera-only rendering temporarily batches source meshes by material to reduce overhead, then restores the editable objects. `scripts/renderSmoothTours.py` can rerender only the tours from a saved corrected option scene without changing the timeline, and refreshes the custom-image masks afterward. They preserve the previous user-supplied Mango by Next Route audio. Exterior stills use EEVEE at 1600 pixels wide with 16 samples; the freshly retaken interior stills retain their Cycles lighting. `renderClientAssets.py` yields between frames and supports cancellation via `output/stopClientAssets`; no single uninterruptible animation loop. The older `render_web_tour.py` and `finish_web_media.py` are legacy pipelines and will overwrite current defaults if rerun.
- Downloads: a separate `.blend` scene and three landscape PDFs for each option. `scripts/finishClientAssets.py` regenerates the option PDFs. Legacy download URLs are server aliases to option 1, without duplicate files. These files stay in Git and are protected by the same password gate. The client's original SketchUp file is not included, and no converted `.skp` export is available.
- Appearance: the page is dark by default, with restrained Sage branding. The orbit viewer keeps a daylight sky with soft clouds and a neutral surrounding ground. The browser model has a 490 × 365 ft rectangular lawn; all six trees sit on grass.
- No analytics, external fonts, or third-party asset requests.

## Verification

`npm test` checks protected asset access, password rejection/acceptance, sessions, logout, origin checks, rate limits, and byte-range serving. Desktop/mobile appearance and interactive controls are checked separately in Chrome.

Generated media are intentionally included in `public/media` so deployment does not require Blender. Raw movie frames are ignored by Git and can be deleted after encoding; rerender them before re-encoding. The server maps older media/download URLs to canonical option assets after authentication. Do not recreate duplicate files at these legacy paths.

Legacy source-model workflow (rerun the client-option pipeline afterward): run `scripts/refineInteriorPresentation.py` against the existing Blender model before `scripts/exportInteriorWeb.py`. The refinement is idempotent and preserves exterior roof vertices, saves a backup, and updates the downloadable model. The export separates the downward-facing roof liner and includes the 45 source light positions. `src/interiorAppearance.js` supplies a seamless concrete finish and tenant-specific fixture lighting. The interior uses contact shadows and multisampled rendering; static fixture shadow maps are refreshed only on viewpoint changes. Exterior and interior cameras use different near/far ranges to preserve depth precision.
