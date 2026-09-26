"""Render a neutral hero and exact finish masks for the browser color picker."""
import bpy
from pathlib import Path
root = Path(__file__).resolve().parents[1]
scene = bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.window.scene = scene
out = root / 'website/public/media/colorPreview'
out.mkdir(exist_ok=True)
areaMaterials = [
    {'clientAreaThree'},
    {'clientAreaFour'},
    # The visible cladding sits in front of the lower wall mesh.
    {'clientAreaFiveWhite', 'Warm light gray Hardie panels'},
]
areas = sorted(set().union(*areaMaterials))

def runColorPreview():
    colors = {name: tuple(next(n for n in bpy.data.materials[name].node_tree.nodes
                              if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value)
              for name in areas}
    settings = (scene.world, scene.camera, scene.render.resolution_x, scene.render.resolution_y, scene.view_settings.exposure)
    meshSlots = {}
    for obj in scene.objects:
        if obj.type == 'MESH' and obj.data not in meshSlots: meshSlots[obj.data] = list(obj.data.materials)
    temporary = []
    try:
        scene.camera = scene.objects['Hero | storefront and service elevation']
        scene.render.resolution_x = 1600; scene.render.resolution_y = 900
        scene.view_settings.exposure = -.3
        for name in areas:
            material = bpy.data.materials[name]
            next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.5, .5, .5, 1)
        scene.render.image_settings.file_format = 'WEBP'; scene.render.image_settings.quality = 95
        scene.render.filepath = str(out / 'neutral.webp')
        bpy.ops.render.render(write_still=True)
        for name in areas:
            next(n for n in bpy.data.materials[name].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = colors[name]
        def matte(name, white):
            material = bpy.data.materials.new(name); material.use_nodes = True
            node = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            node.inputs['Base Color'].default_value = (0, 0, 0, 1)
            node.inputs['Specular IOR Level'].default_value = 0
            node.inputs['Emission Color'].default_value = (white, white, white, 1)
            node.inputs['Emission Strength'].default_value = 1
            temporary.append(material)
            return material
        black = matte('previewBlackMatte', 0); white = matte('previewWhiteMatte', 1)
        world = bpy.data.worlds.new('previewBlackWorld'); world.use_nodes = True
        next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = 0
        scene.world = world
        scene.render.image_settings.file_format = 'PNG'
        for materials, number in zip(areaMaterials, [3, 4, 5]):
            for mesh, slots in meshSlots.items():
                for index, material in enumerate(slots): mesh.materials[index] = white if material and material.name in materials else black
            scene.render.filepath = str(out / f'area{number}.png')
            bpy.ops.render.render(write_still=True)
    finally:
        for mesh, slots in meshSlots.items():
            for index, material in enumerate(slots): mesh.materials[index] = material
        for name in areas:
            next(n for n in bpy.data.materials[name].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = colors[name]
        scene.world, scene.camera, scene.render.resolution_x, scene.render.resolution_y, scene.view_settings.exposure = settings
        for material in temporary: bpy.data.materials.remove(material)
        if 'world' in locals(): bpy.data.worlds.remove(world)
    print('Color preview neutral image and masks ready')
    return None

bpy.app.timers.register(runColorPreview, first_interval=.1)
