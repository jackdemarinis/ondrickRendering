"""Export the complete presentation model and measured navigation data without saving Blender."""
import bpy, bmesh, json
from pathlib import Path
from mathutils import Vector
root = Path(__file__).resolve().parents[1]
scene = bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.window.scene = scene
out = Path(globals().get('exportDirectory', root/'website/public/media'))
out.mkdir(parents=True, exist_ok=True)
allowed = {'Building','Site','Context','Vehicles | illustrative entourage','interiorArchitecture','interiorSteelIllustrative','interiorFinishesIllustrative','interiorFixturesIllustrative','interiorLightingIllustrative'}
groups = {}; colliders = []; counts = {}; dg = bpy.context.evaluated_depsgraph_get()
for obj in list(scene.objects):
    if obj.type != 'MESH' or obj.hide_render or not any(c.name in allowed for c in obj.users_collection) or obj.name == 'Surrounding ground': continue
    for c in obj.users_collection:
        if c.name in allowed: counts[c.name] = counts.get(c.name,0)+1
    if any(word in obj.name.lower() for word in ['wall','door','column',' ohd ']):
        points = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
        lo = [min(p[i] for p in points) for i in range(3)]; hi = [max(p[i] for p in points) for i in range(3)]
        if lo[2] < 1.8 and hi[2] > .35:
            colliders.append({'name':obj.name,'min':[lo[0],-hi[1]],'max':[hi[0],-lo[1]]})
    ev = obj.evaluated_get(dg); mesh = ev.to_mesh(); mesh.calc_loop_triangles()
    points = [tuple(obj.matrix_world @ v.co) for v in mesh.vertices]
    for tri in mesh.loop_triangles:
        mat = mesh.materials[tri.material_index] if tri.material_index < len(mesh.materials) else None
        key = 'interiorRoofLinerIllustrative' if obj.name.startswith('roofInteriorLiner') else (mat.name if mat else 'defaultMaterial')
        group = groups.setdefault(key,{'mat':mat,'vertices':[],'faces':[]})
        n = len(group['vertices']); group['vertices'].extend(points[k] for k in tri.vertices); group['faces'].append((n,n+1,n+2))
    ev.to_mesh_clear()
web = bpy.data.scenes.new('interiorWebExport'); bpy.context.window.scene = web
for name, group in groups.items():
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(group['vertices'],[],group['faces']); mesh.update()
    bm = bmesh.new(); bm.from_mesh(mesh); bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001); bm.to_mesh(mesh); bm.free()
    material = bpy.data.materials.new('web'+name); material.use_nodes = True
    node = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    source = group['mat']; color = list(source.diffuse_color) if source else [.5,.5,.5,1]
    node.inputs['Base Color'].default_value = (*color[:3],1); node.inputs['Roughness'].default_value=.7
    if any(k in name.lower() for k in ['steel','metal','galvanized','alloy']): node.inputs['Metallic'].default_value=.3; node.inputs['Roughness'].default_value=.45
    if 'glaz' in name.lower() or 'glass' in name.lower():
        # Preserve clear glazing instead of replacing it with opaque dark metal.
        node.inputs['Base Color'].default_value=(.93,.97,1,1)
        node.inputs['Metallic'].default_value=0
        node.inputs['Roughness'].default_value=.04
        node.inputs['Transmission Weight'].default_value=.96
        node.inputs['IOR'].default_value=1.45
    if source and source.use_nodes:
        original = next((n for n in source.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if original and original.inputs['Emission Strength'].default_value > 0:
            node.inputs['Emission Color'].default_value=original.inputs['Emission Color'].default_value
            node.inputs['Emission Strength'].default_value=min(2,original.inputs['Emission Strength'].default_value)
    mesh.materials.append(material); obj=bpy.data.objects.new(name,mesh); web.collection.objects.link(obj)
viewpoints={}
for number in range(1,5):
    cam=scene.objects['interiorUnit'+str(number)]; p=cam.location; direction=cam.rotation_euler.to_quaternion() @ Vector((0,0,-1))
    viewpoints['unit'+str(number)]={'position':[p.x,p.z,-p.y],'target':[p.x+direction.x,p.z+direction.z,-p.y-direction.y],'unit':number}
lights=[{'name':obj.name,'position':[obj.location.x,obj.location.z,-obj.location.y],'unit':1+sum(obj.location.x>edge*.3048 for edge in [72,120,168])} for obj in scene.objects if obj.type=='LIGHT' and any(c.name=='interiorLightingIllustrative' for c in obj.users_collection)]
metadata={'lights':lights,'viewpoints':viewpoints,'colliders':colliders,'sourceCollections':counts,'feetToMeters':.3048}
(out/'interiorNavigation.json').write_text(json.dumps(metadata,separators=(',',':')))
bpy.ops.export_scene.gltf(filepath=str(out/'ondrick.glb'),export_format='GLB',use_active_scene=True,export_animations=False,export_cameras=False,export_lights=False,export_yup=True)
print('INTERIOR_WEB_EXPORT',json.dumps({'materials':len(groups),'bytes':(out/'ondrick.glb').stat().st_size,'collections':counts,'colliders':len(colliders)}),flush=True)
bpy.context.window.scene = scene
for obj in list(web.objects):
    mesh = obj.data
    materials = list(mesh.materials)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    for material in materials:
        if material.users == 0: bpy.data.materials.remove(material)
bpy.data.scenes.remove(web)
