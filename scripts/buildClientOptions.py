"""Apply the September client markup to the loaded source model through Blender MCP.

Run once against output/ondrick-672-fuller.blend. Saves separate option files;
the source model remains unchanged. Coordinates and materials use the source model.
"""
import bpy
import bmesh
import json
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
scene = bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.window.scene = scene
feet = .3048
assert not scene.get('clientOptionsPrepared'), 'Reload the original before rerunning.'
canopyCenter = (75 - (29 + 2 / 3)) / 2
canopyMin = canopyCenter - 13.5
canopyMax = canopyCenter + 13.5
accentMin = 0.
accentMax = 45 + 1 / 3

def bounds(obj):
    points = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return [(min(p[i] for p in points) / feet, max(p[i] for p in points) / feet) for i in range(3)]

removed = []
for obj in list(scene.objects):
    isSupport = obj.name.startswith(('Canopy steel tie rod', 'Canopy wall anchor'))
    if obj.name.startswith('SW canopy') or (isSupport and bounds(obj)[0][0] > 0):
        removed.append(obj.name)
        bpy.data.objects.remove(obj, do_unlink=True)

for name in ['SE canopy | documented width', 'SE canopy fascia']:
    obj = bpy.data.objects[name]
    for vertex in obj.data.vertices:
        vertex.co.y = (canopyCenter + (vertex.co.y / feet - canopyCenter) * 27 / (45 + 1 / 3)) * feet
    obj.data.update()
    obj['clientWidthFt'] = 27.

# Re-space the five existing supports without changing rod/anchor thickness.
for obj in scene.objects:
    if obj.name.startswith(('Canopy steel tie rod', 'Canopy wall anchor')):
        oldCenter = sum(bounds(obj)[1]) / 2
        newCenter = canopyCenter + (oldCenter - canopyCenter) * 25 / (43 + 1 / 3)
        obj.location.y += (newCenter - oldCenter) * feet

sourceMetal = bpy.data.materials['Satin warm-gray vertical metal | finish assumed']
sourceLower = bpy.data.materials['Warm light gray Hardie panels']
areaThree = sourceMetal.copy(); areaThree.name = 'clientAreaThree'
areaFour = sourceMetal.copy(); areaFour.name = 'clientAreaFour'
areaFive = sourceLower.copy(); areaFive.name = 'clientAreaFiveWhite'

def setColor(material, color):
    node = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    assert not node.inputs['Base Color'].is_linked
    node.inputs['Base Color'].default_value = (*color, 1)
    material.diffuse_color = (*color, 1)

setColor(areaFive, (.82, .82, .80))
for obj in scene.objects:
    if obj.type != 'MESH' or not obj.name.startswith(tuple(f + suffix for f in ['SW', 'SE', 'NW', 'NE'] for suffix in [' wall', ' vertical panel rib'])):
        continue
    face = obj.name[:2]
    # Split surfaces at exact finish boundaries; preserve interior face materials.
    cuts = [(2, 10)]
    if face == 'SE': cuts += [(1, canopyMin), (1, canopyMax), (1, 45 + 1 / 3)]
    if face == 'SW': cuts += [(0, 20)]
    mesh = bmesh.new(); mesh.from_mesh(obj.data)
    inverse = obj.matrix_world.inverted()
    for axis, distance in cuts:
        worldPoint = Vector((0, 0, 0)); worldPoint[axis] = distance * feet
        worldNormal = Vector((0, 0, 0)); worldNormal[axis] = 1
        bmesh.ops.bisect_plane(mesh, geom=list(mesh.verts) + list(mesh.edges) + list(mesh.faces),
            dist=.000001, plane_co=inverse @ worldPoint,
            plane_no=obj.matrix_world.to_3x3().transposed() @ worldNormal)
    mesh.to_mesh(obj.data); mesh.free()
    indices = []
    for material in [areaThree, areaFour, areaFive]:
        obj.data.materials.append(material); indices.append(len(obj.data.materials) - 1)
    for polygon in obj.data.polygons:
        oldMaterial = obj.data.materials[polygon.material_index]
        if oldMaterial not in [sourceMetal, sourceLower]: continue
        center = obj.matrix_world @ polygon.center / feet
        lower = center.z < 10.00001 and ((face == 'SW' and center.x < 20.00001) or (face == 'SE' and center.y < 45 + 1 / 3 + .00001))
        accent = face == 'SE' and accentMin - .00001 <= center.y <= accentMax + .00001 and center.z >= 10
        polygon.material_index = indices[2 if lower else 0 if accent else 1]
    obj.data.update()

cornerScript = root / 'scripts/fixEntranceCorner.py'
exec(compile(cornerScript.read_text(), str(cornerScript), 'exec'), {'__file__': str(cornerScript)})

forestGreen = (.018, .065, .033)
lightGray = (.57, .59, .58)
def selectOption(number):
    setColor(areaThree, forestGreen if number == 1 else lightGray)
    setColor(areaFour, lightGray if number == 1 else forestGreen)
    scene['clientColorOption'] = number

scene['clientOptionsPrepared'] = True
scene['clientRevision'] = 'September 21 markup; September 26 confirmed canopy width and area 3 boundaries'
scene['clientAreaThreeBoundsYFt'] = [accentMin, accentMax]
scene['clientColorNote'] = 'Illustrative forest green, light gray and white; manufacturer finish codes not supplied'
scene.camera = bpy.data.objects['Hero | storefront and service elevation']
scene.render.resolution_x = 2400
scene.render.resolution_y = 1350
scene.render.resolution_percentage = 100
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.view_settings.exposure = -1.35
selectOption(1)
bpy.context.view_layer.update()
canopyBounds = bounds(bpy.data.objects['SE canopy | documented width'])
assert abs(canopyBounds[1][1] - canopyBounds[1][0] - 27) < .0001
assert max(abs(canopyBounds[1][i] - [canopyMin, canopyMax][i]) for i in range(2)) < .0001
assert not any(o.name.startswith('SW canopy') for o in scene.objects)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
            area.spaces.active.overlay.show_overlays = False
report = {'canopyWidthFt': 27, 'areaThreeBoundsYFt': [accentMin, accentMax], 'removedObjects': removed,
          'sourcePreserved': True, 'colors': {'forestGreenLinear': forestGreen, 'lightGrayLinear': lightGray},
          'placement': '27-foot canopy centered on previous front canopy; area 3 spans full 45-foot 4-inch entrance frontage per corrected elevation'}
(root / 'output/clientOptionsValidation.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report))

def renderOptions():
    statusPath = root / 'output/clientOptionsStatus.json'
    try:
        for number in [1, 2]:
            selectOption(number)
            statusPath.write_text(json.dumps({'status': 'rendering', 'option': number}))
            scene.render.image_settings.file_format = 'PNG'
            scene.render.filepath = str(root / f'output/clientOption{number}.png')
            bpy.ops.wm.save_as_mainfile(filepath=str(root / f'website/public/downloads/clientOption{number}.blend'))
            bpy.ops.render.render(write_still=True)
            scene.render.image_settings.file_format = 'WEBP'
            scene.render.image_settings.quality = 95
            bpy.data.images['Render Result'].save_render(str(root / f'website/public/media/clientOption{number}.webp'), scene=scene)
        selectOption(1)
        statusPath.write_text(json.dumps({'status': 'complete', 'options': [1, 2]}))
    except Exception as error:
        statusPath.write_text(json.dumps({'status': 'failed', 'error': str(error)}))
        raise
    return None

bpy.app.driver_namespace['renderClientOptions'] = renderOptions
