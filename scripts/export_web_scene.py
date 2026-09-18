"""Export a presentation copy only. Never saves changes to the source blend."""
import bpy, bmesh, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=bpy.data.scenes['Ondrick | 672 Fuller Road'];bpy.context.window.scene=s
out=ROOT/'website/public/media';out.mkdir(parents=True,exist_ok=True)
# Consolidate evaluated geometry by material: thousands of tiny panels become
# a few dozen draw calls. World coordinates, surfaces and openings are retained.
groups={};dg=bpy.context.evaluated_depsgraph_get()
allowed={'Building','Site','Context','Vehicles | illustrative entourage'}
for o in list(s.objects):
    if o.type!='MESH' or o.hide_render or not any(c.name in allowed for c in o.users_collection):continue
    if o.name=='Surrounding ground':continue
    ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
    points=[tuple(o.matrix_world@v.co) for v in me.vertices]
    for tri in me.loop_triangles:
        mat=me.materials[tri.material_index] if tri.material_index<len(me.materials) else None
        key=mat.name if mat else 'Default'
        g=groups.setdefault(key,{'mat':mat,'v':[],'f':[]})
        n=len(g['v']);g['v'].extend(points[k] for k in tri.vertices);g['f'].append((n,n+1,n+2))
    ev.to_mesh_clear()
web=bpy.data.scenes.new('Web export');bpy.context.window.scene=web
for name,g in groups.items():
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(g['v'],[],g['f']);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.to_mesh(mesh);bm.free()
    m=bpy.data.materials.new('Web | '+name);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');src=g['mat']
    color=list(src.diffuse_color) if src else [.5,.5,.5,1]
    p.inputs['Base Color'].default_value=(*color[:3],1)
    p.inputs['Roughness'].default_value=.7
    if any(k in name.lower() for k in ['steel','metal','galvanized','alloy']):
        p.inputs['Metallic'].default_value=.3;p.inputs['Roughness'].default_value=.45
    if 'glaz' in name.lower() or 'glass' in name.lower():
        p.inputs['Base Color'].default_value=(.055,.095,.105,1);p.inputs['Metallic'].default_value=.25;p.inputs['Roughness'].default_value=.2
    mesh.materials.append(m);o=bpy.data.objects.new(name,mesh);web.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=str(out/'ondrick.glb'),export_format='GLB',use_active_scene=True,export_animations=False,export_cameras=False,export_lights=False,export_yup=True)
print('WEB EXPORT COMPLETE',len(groups),(out/'ondrick.glb').stat().st_size,flush=True)
