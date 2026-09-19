"""Refine illustrative finishes and liner clearance; preserve the measured exterior."""
import bpy, json, shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
scene=bpy.data.scenes['Ondrick | 672 Fuller Road']
source=root/'output/ondrick-672-fuller.blend'
backup=root/'output/ondrickBeforeInteriorRefinement.blend'
if not backup.exists(): shutil.copy2(source,backup)
roofs={o.name:[tuple(v.co) for v in o.data.vertices] for o in scene.objects if o.name.startswith('Roof plane')}
for obj in scene.objects:
    if obj.name.startswith('roofInteriorLiner'):
        for vertex in obj.data.vertices:
            y=vertex.co.y/.3048
            vertex.co.z=(24+min(y,75-y)/12)*.3048-.0254
        obj['dimensionStatus']='Illustrative liner set one inch below documented exterior roof; roof elevations unchanged'
    if obj.name.startswith('tenantWall'):
        for vertex in obj.data.vertices:
            if vertex.co.z>7:
                y=vertex.co.y/.3048
                vertex.co.z=(24+min(y,75-y)/12)*.3048-.0254
for name,color,roughness in [
    ('interiorWarmWhiteLinerIllustrative',(.26,.35,.40),.62),
    ('interiorOffWhiteWallIllustrative',(.28,.36,.40),.72),
    ('interiorConcreteIllustrative',(.32,.33,.31),.44)]:
    material=bpy.data.materials[name]
    node=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    material.diffuse_color=(*color,1)
    node.inputs['Base Color'].default_value=(*color,1)
    node.inputs['Roughness'].default_value=roughness
    if 'Concrete' in name:
        for n in material.node_tree.nodes:
            if n.type=='BUMP': n.inputs['Strength'].default_value=.07; n.inputs['Distance'].default_value=.002
ceiling=bpy.data.materials.get('interiorRoofLinerIllustrative')
if not ceiling:
    ceiling=bpy.data.materials['interiorWarmWhiteLinerIllustrative'].copy()
    ceiling.name='interiorRoofLinerIllustrative'
ceiling.diffuse_color=(.65,.67,.65,1)
next(n for n in ceiling.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=ceiling.diffuse_color
for obj in scene.objects:
    if obj.name.startswith('roofInteriorLiner'): obj.data.materials.clear(); obj.data.materials.append(ceiling)
assert all(roofs[o.name]==[tuple(v.co) for v in o.data.vertices] for o in scene.objects if o.name in roofs)
bpy.ops.wm.save_as_mainfile(filepath=str(source))
shutil.copy2(source,root/'website/public/downloads/ondrick-672-fuller.blend')
print('REFINEMENT: exterior roof vertices unchanged; liner clearance 25.4 mm; illustrative finishes updated',flush=True)
