"""Render both full option packages in the live Blender MCP session.

Load buildClientOptions.py first, then execute this script in its namespace.
Progress is written between frames so the long job can be monitored externally.
"""
import math
import time

heroCamera = scene.objects['Hero | storefront and service elevation']
heroMatrix = heroCamera.matrix_world.copy()
heroLens = heroCamera.data.lens
statusPath = root / 'output/clientAssetsStatus.json'
startedAt = time.time()

def reportProgress(**fields):
    statusPath.write_text(json.dumps({'elapsedSeconds': round(time.time() - startedAt), **fields}))

def renderImage(option, name, camera, width, height, exposure=-1.35):
    reportProgress(status='renderingStill', option=option, view=name)
    scene.camera = scene.objects[camera]
    scale = min(1, 1600 / width)
    scene.render.resolution_x = round(width * scale); scene.render.resolution_y = round(height * scale)
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 24; scene.cycles.use_denoising = True
    scene.view_settings.exposure = -.3
    scene.render.image_settings.file_format = 'PNG'
    output = root / f'output/clientOption{option}'
    output.mkdir(exist_ok=True)
    scene.render.filepath = str(output / f'{name}.png')
    bpy.ops.render.render(write_still=True)
    scene.render.image_settings.file_format = 'WEBP'
    scene.render.image_settings.quality = 95
    media = root / f'website/public/media/option{option}'
    media.mkdir(exist_ok=True)
    bpy.data.images['Render Result'].save_render(str(media / f'{name}.webp'), scene=scene)

def clientAssetSteps():
    restoreGeometry = None
    try:
        scene.render.use_persistent_data = True
        scene.render.engine = 'BLENDER_EEVEE'
        scene.eevee.taa_render_samples = 16
        scene.eevee.use_raytracing = False
        bpy.data.objects['Late-summer sun'].data.energy = 2.5
        for option in [1, 2]:
            selectOption(option)
            heroCamera.matrix_world = heroMatrix; heroCamera.data.lens = heroLens
            for name, camera, width, height in [
                ('hero', 'Hero | storefront and service elevation', 2400, 1350),
                ('service', 'Support | service facade', 2400, 1100),
                ('site', 'Support | parcel context', 2400, 1350),
                ('parking', 'Detail | finished parking and storefront', 2400, 1350),
                ('plan', 'Plan | reference parking layout', 2000, 1600),
                ('interiorUnit1', 'interiorUnit1', 1600, 1000),
                ('interiorUnit4', 'interiorUnit4', 1600, 1000),
            ]:
                # Interior stills were already retaken; exterior paint does not change them.
                if name.startswith('interior') and (root / f'website/public/media/option{option}/{name}.webp').exists(): continue
                if camera in scene.objects:
                    renderImage(option, name, camera, width, height, 0 if name.startswith('interior') else -1.35)
                    yield
            scene.camera = heroCamera; scene.view_settings.exposure = -.3
            scene.render.resolution_x = 2400; scene.render.resolution_y = 1350
            scene.render.image_settings.file_format = 'PNG'
            scene.render.filepath = str(root / f'output/clientOption{option}/hero.png')
            bpy.ops.wm.save_as_mainfile(filepath=str(root / f'website/public/downloads/clientOption{option}.blend'))
            reportProgress(status='exportingModel', option=option)
            exportScript = root / 'scripts/exportInteriorWeb.py'
            exec(compile(exportScript.read_text(), str(exportScript), 'exec'), {
                '__file__': str(exportScript), 'exportDirectory': root / f'website/public/media/option{option}'})
            bpy.context.window.scene = scene
            yield
        # Batch only the animation pass; source objects remain editable and exports unchanged.
        batchScript = root / 'scripts/batchRenderGeometry.py'
        batchNamespace = {'__file__': str(batchScript)}
        exec(compile(batchScript.read_text(), str(batchScript), 'exec'), batchNamespace)
        restoreGeometry = batchNamespace['batchRenderGeometry'](scene)
        for option in [1, 2]:
            selectOption(option)
            scene.camera = heroCamera; heroCamera.data.lens = 43
            scene.render.engine = 'BLENDER_EEVEE'
            scene.eevee.taa_render_samples = 8
            scene.eevee.use_raytracing = False
            bpy.data.objects['Late-summer sun'].data.energy = 2.5
            scene.view_settings.exposure = -.3
            scene.render.resolution_x = 1280; scene.render.resolution_y = 720
            scene.render.image_settings.file_format = 'PNG'; scene.render.fps = 30
            frames = root / f'output/clientOption{option}/smoothTourFrames'
            frames.mkdir(exist_ok=True)
            for frame in range(1, 301):
                reportProgress(status='renderingTour', option=option, frame=frame, totalFrames=300)
                t = (frame - 1) / 299; t = t * t * (3 - 2 * t)
                target = Vector((100 * feet, 20 * feet, 10 * feet))
                angle = math.radians(-143 + 55 * t)
                heroCamera.location = target + Vector((math.cos(angle) * 97, math.sin(angle) * 97, 11 + 8 * t))
                heroCamera.rotation_euler = (target - heroCamera.location).to_track_quat('-Z', 'Y').to_euler()
                # Camera-only motion: avoid a full timeline/depsgraph evaluation.
                scene.render.filepath = str(frames / f'{frame:04d}.png')
                bpy.ops.render.render(write_still=True)
                yield
        restoreGeometry(); restoreGeometry = None
        selectOption(1)
        heroCamera.matrix_world = heroMatrix; heroCamera.data.lens = heroLens
        scene.render.resolution_x = 2400; scene.render.resolution_y = 1350
        scene.view_settings.exposure = -.3
        reportProgress(status='complete', options=[1, 2])
    except Exception as error:
        reportProgress(status='failed', error=str(error))
        raise
    finally:
        if restoreGeometry: restoreGeometry()
        heroCamera.matrix_world = heroMatrix; heroCamera.data.lens = heroLens
        selectOption(1)
steps = clientAssetSteps()

def runClientAssets():
    # Yield the UI between frames, permitting MCP edits and clean cancellation.
    if (root / 'output/stopClientAssets').exists():
        steps.close()
        reportProgress(status='stopped')
        return None
    try:
        next(steps)
        return .05
    except StopIteration:
        return None

bpy.app.driver_namespace['runClientAssets'] = runClientAssets
