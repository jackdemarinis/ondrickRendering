import bpy,sys
from pathlib import Path
root=Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering')
scene=bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.window.scene=scene
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.cycles.samples=48;scene.cycles.use_denoising=True
# Retain the configured device from the saved working scene.
for name in ['interiorUnit1','interiorUnit4']:
    scene.camera=bpy.data.objects[name]
    scene.render.filepath=str(root/'output'/f'{name}.png')
    bpy.ops.render.render(write_still=True)
cutaway=bpy.data.scenes['interiorCutaway']
bpy.context.window.scene=cutaway
cutaway.render.resolution_x=2000;cutaway.render.resolution_y=950;cutaway.render.resolution_percentage=100
cutaway.cycles.samples=32;cutaway.cycles.use_denoising=True
cutaway.cycles.device=scene.cycles.device
cutaway.render.filepath=str(root/'output/interiorPlan.png')
bpy.ops.render.render(write_still=True)
