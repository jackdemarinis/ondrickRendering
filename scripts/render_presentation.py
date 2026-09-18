"""Render the saved project locally; preview mode uses small samples."""
import bpy, sys, bmesh
from pathlib import Path
ROOT=Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering')
s=bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.window.scene=s
preview='--preview' in sys.argv
# Compact site meshes after triangulation (old preview saves retained unused vertices).
for name in ['Paved forecourt and service yard','East work apron','MassGIS parcel surface | 0181-00004','Surrounding ground']:
    o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data);bm.free()
if '--cpu' in sys.argv:
    s.cycles.device='CPU'
else:
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='METAL';p.get_devices()
        for d in p.devices:d.use=d.type=='METAL'
        s.cycles.device='GPU'
    except Exception:s.cycles.device='CPU'
print('RENDER DEVICE:',s.cycles.device,flush=True)
s.render.resolution_percentage=45 if preview else 100
s.cycles.samples=24 if preview else 128
views=[('Hero | storefront and service elevation','hero'),
       ('Support | service facade','service'),('Support | parcel context','site')]
if bpy.data.objects.get('Detail | finished parking and storefront'):
    views.append(('Detail | finished parking and storefront','parking'))
if bpy.data.objects.get('Plan | reference parking layout'):
    views.append(('Plan | reference parking layout','plan'))
if '--parking-review' in sys.argv:
    views=[v for v in views if v[1] in ('hero','parking')]
if not preview and '--preserve-scene' not in sys.argv:
    s.camera=bpy.data.objects[views[0][0]]
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.clip_start=.2;a.spaces.active.clip_end=1800
                a.spaces.active.region_3d.view_perspective='CAMERA'
                a.spaces.active.region_3d.view_camera_zoom=12
                a.spaces.active.overlay.show_overlays=False
                modes=[i.identifier for i in a.spaces.active.shading.bl_rna.properties['type'].enum_items]
                if 'MATERIAL' in modes:a.spaces.active.shading.type='MATERIAL'
                a.spaces.active.shading.use_scene_world=False
    s.render.filepath=str(ROOT/'output/client-hero.png')
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output/ondrick-672-fuller.blend'))
for name,file in views:
    s.camera=bpy.data.objects[name]
    s.render.resolution_y=1100 if file=='service' else 1600 if file=='plan' else 1350
    s.render.filepath=str(ROOT/'output'/f'{"preview" if preview else "client"}-{file}.png')
    bpy.ops.render.render(write_still=True)
print('PRESENTATION RENDERS COMPLETE',flush=True)
