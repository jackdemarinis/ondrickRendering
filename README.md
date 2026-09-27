# Ondrick rendering

The current client presentation is in `website/`. See [website setup and deployment](website/README.md).

- `website/public/media/option1/` and `option2/`: final stills, ten-second tours and browser models.
- `website/public/media/colorPreview/`: masks and neutral image for custom finishes.
- `website/public/downloads/`: the two Blender scenes and PDFs.
- `scripts/buildClientOptions.py`, `renderClientAssets.py`, `renderColorPreview.py`, `fixEntranceCorner.py`, `renderSmoothTours.py`, and `finishClientAssets.py`: current rendering pipeline. Other scripts document earlier model construction and refinement; they are not deployment inputs.
- Root CAD, PDF and SketchUp files: original architectural sources; preserve these.
- `output/` and `references/`: local source models, render masters, backups and reference material, excluded from deployment.
- `artifacts/`, `tmp/`, and `website/dist/`: local generated checks and build output, excluded from Git and Docker.

Railway uses the root Dockerfile. Its context includes only the website inputs and project notes. Code and media build in separate cacheable stages. Old public URLs resolve through server aliases rather than duplicated binaries. Historical Git objects are retained; this cleanup does not rewrite shared history.
