"""Render only the 30 fps tours from an already corrected, saved option scene."""
import bpy
import json
import math
import time
import sys
from pathlib import Path
from mathutils import Vector
root = Path(__file__).resolve().parents[1]
scene = bpy.data.scenes['Ondrick | 672 Fuller Road']
assert scene.get('entranceCornerMitered')
heroCamera = scene.objects['Hero | storefront and service elevation']
heroMatrix = heroCamera.matrix_world.copy(); heroLens = heroCamera.data.lens
started = time.time(); status = root / 'output/clientAssetsStatus.json'
ns = {'__file__': str(root / 'scripts/batchRenderGeometry.py')}
exec(compile(Path(ns['__file__']).read_text(), ns['__file__'], 'exec'), ns)
restore = ns['batchRenderGeometry'](scene)
scene.camera = heroCamera; heroCamera.data.lens = 43
scene.eevee.taa_render_samples = 8; scene.eevee.use_raytracing = False
scene.render.resolution_x = 1280; scene.render.resolution_y = 720; scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'; scene.render.fps = 30
scene.view_settings.exposure = -.3
try:
    for option in ([1] if '--probe' in sys.argv else [1, 2]):
        for name, color in [('clientAreaThree', (.018,.065,.033) if option == 1 else (.57,.59,.58)),
                            ('clientAreaFour', (.57,.59,.58) if option == 1 else (.018,.065,.033))]:
            material = bpy.data.materials[name]
            next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*color, 1)
            material.diffuse_color = (*color, 1)
        frames = root / f'output/clientOption{option}/smoothTourFrames'; frames.mkdir(exist_ok=True)
        for frame in range(1, 2 if '--probe' in sys.argv else 301):
            status.write_text(json.dumps({'status': 'renderingTour', 'option': option, 'frame': frame, 'totalFrames': 300, 'elapsedSeconds': round(time.time()-started)}))
            t = (frame - 1) / 299; t = t * t * (3 - 2 * t)
            target = Vector((100 * .3048, 20 * .3048, 10 * .3048)); angle = math.radians(-143 + 55 * t)
            heroCamera.location = target + Vector((math.cos(angle) * 97, math.sin(angle) * 97, 11 + 8 * t))
            heroCamera.rotation_euler = (target - heroCamera.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = str(frames / f'{frame:04d}.png')
            bpy.ops.render.render(write_still=True)
    status.write_text(json.dumps({'status': 'complete', 'options': [1,2], 'elapsedSeconds': round(time.time()-started)}))
except Exception as error:
    status.write_text(json.dumps({'status': 'failed', 'error': str(error)})); raise
finally:
    restore(); heroCamera.matrix_world = heroMatrix; heroCamera.data.lens = heroLens
if '--probe' in sys.argv: sys.exit(0)
# Refresh the custom preview masks against the same corrected corner geometry.
p = root / 'scripts/renderColorPreview.py'; ns = {'__file__': str(p)}
exec(compile(p.read_text(), str(p), 'exec'), ns)
bpy.app.timers.unregister(ns['runColorPreview']); ns['runColorPreview']()
