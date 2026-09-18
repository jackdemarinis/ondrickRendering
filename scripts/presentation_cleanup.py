"""Finish the existing scene without changing plan-derived building geometry.
Run inside Blender after opening the existing project. No paid/generative APIs.
"""
import bpy, math, json, hashlib, struct, bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from pathlib import Path

ROOT = Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering')
F = .3048
s = bpy.context.scene
bpy.context.view_layer.update()

def geometry_digest():
    h = hashlib.sha256()
    for o in sorted(bpy.data.collections['Building'].objects, key=lambda x:x.name):
        h.update(o.name.encode())
        if o.type == 'MESH':
            for v in o.data.vertices:
                h.update(struct.pack('ddd', *(o.matrix_world @ v.co)))
    return h.hexdigest()

before = geometry_digest()
checkpoint = ROOT/'output/ondrick-before-presentation-cleanup.blend'
if not checkpoint.exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(checkpoint), copy=True)

# Remove only the unverified neighboring massing; preserve it in the checkpoint.
prefixes = ('Existing western', 'Existing west generic', 'DPW context', 'DPW pale',
            'Across-road industrial')
removed = []
for o in list(bpy.data.collections['Context'].objects):
    if o.name.startswith(prefixes):
        removed.append(o.name)
        bpy.data.objects.remove(o, do_unlink=True)

def footprint(o):
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return [(min(v.x for v in vs)/F,min(v.y for v in vs)/F),
            (max(v.x for v in vs)/F,min(v.y for v in vs)/F),
            (max(v.x for v in vs)/F,max(v.y for v in vs)/F),
            (min(v.x for v in vs)/F,max(v.y for v in vs)/F)]

def inside(p, poly):
    x,y=p; result=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            result=not result
    return result

# Constrained triangulation shares exact edges. No grass, gravel or asphalt
# exists beneath another finish, even when viewed at grazing orbit angles.
t=json.loads((ROOT/'references/site/site-transform.json').read_text())
parcel=[(x-35,y-155) for x,y in t['parcel_local_ft'][:-1]]
pave=[(-35,-119),(-35,119),(0,125),(178,125),(260,90),(276,-53),(200,-103),(100,-116)]
apron=[(-25,125),(145,125),(150,172),(-25,172)]
outer=[(-2200,-2200),(2200,-2200),(2200,2200),(-2200,2200)]
holes=[footprint(o) for o in s.objects if o.type=='MESH' and
       (o.name.startswith(('Footprint slab','Service door concrete threshold')) or
        o.name in ('SE entrance concrete apron','SW storefront sidewalk','Fuller Road | observed frontage'))]
polys=[outer,parcel,pave,apron]+holes
vs=[];edges=[]
for poly in polys:
    start=len(vs);vs += [Vector((x*F,y*F)) for x,y in poly]
    edges += [(start+i,start+(i+1)%len(poly)) for i in range(len(poly))]
v,e,faces,_,_,_=delaunay_2d_cdt(vs,edges,[],0,0.00001)
groups=[[],[],[],[]]
area=[0.,0.,0.,0.]
for face in faces:
    p=sum((v[i] for i in face),Vector((0,0)))/len(face)/F
    if any(inside(p,h) for h in holes): continue
    k=0 if inside(p,pave) else 1 if inside(p,apron) else 2 if inside(p,parcel) else 3
    groups[k].append(face)
    a,b,c=[v[i] for i in face[:3]]
    area[k]+=abs((b-a).cross(c-a))/2
for name in ('Surrounding ground','MassGIS parcel surface | 0181-00004',
             'Paved forecourt and service yard','East work apron'):
    if name in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
surface_names=['Paved forecourt and service yard','East work apron',
               'MassGIS parcel surface | 0181-00004','Surrounding ground']
material_names=['Pavement | fine aggregate','Existing pavement | weathered',
                'Compacted gravel work area','Dry summer grass verge']
for k,fs in enumerate(groups):
    used=sorted({i for f in fs for i in f});remap={old:new for new,old in enumerate(used)}
    me=bpy.data.meshes.new(surface_names[k]);me.from_pydata([(v[i].x,v[i].y,-.28*F) for i in used],[],[tuple(remap[i] for i in f) for f in fs]);me.update()
    o=bpy.data.objects.new(surface_names[k],me)
    bpy.data.collections['Context' if k==3 else 'Site'].objects.link(o)
    me.materials.append(bpy.data.materials[material_names[k]])
    o['surface_note']='Disjoint constrained triangulation; planar grade illustrative, not surveyed'

# Natural, world-scale texture: millimetre aggregate rather than stretched noise.
def ground_material(name, dark, light, scale, bump_distance):
    m=bpy.data.materials[name];m.use_nodes=True;ns=m.node_tree.nodes;ns.clear();lk=m.node_tree.links
    out=ns.new('ShaderNodeOutputMaterial');bs=ns.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value=.83;lk.new(bs.outputs['BSDF'],out.inputs['Surface'])
    pos=ns.new('ShaderNodeNewGeometry')
    macro=ns.new('ShaderNodeTexNoise');macro.inputs['Scale'].default_value=.35;macro.inputs['Detail'].default_value=3
    lk.new(pos.outputs['Position'],macro.inputs['Vector'])
    ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*dark,1);ramp.color_ramp.elements[1].color=(*light,1)
    lk.new(macro.outputs['Fac'],ramp.inputs[0]);lk.new(ramp.outputs['Color'],bs.inputs['Base Color'])
    fine=ns.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=scale;fine.inputs['Detail'].default_value=2
    lk.new(pos.outputs['Position'],fine.inputs['Vector'])
    bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=bump_distance
    lk.new(fine.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
    m.diffuse_color=(*[(a+b)/2 for a,b in zip(dark,light)],1)

ground_material(material_names[0],(.035,.042,.047),(.060,.068,.075),320,.0015)
ground_material(material_names[1],(.10,.108,.112),(.145,.151,.151),230,.002)
ground_material(material_names[2],(.17,.15,.115),(.24,.22,.17),95,.008)
ground_material(material_names[3],(.028,.060,.018),(.075,.115,.033),115,.012)
ground_material('Cast concrete',(.39,.39,.365),(.46,.455,.425),210,.001)

for name,color,metal,rough in [
 ('Satin warm-gray vertical metal | finish assumed',(.29,.315,.32),.3,.34),
 ('Standing seam galvanized charcoal',(.10,.135,.16),.55,.30),
 ('Warm light gray Hardie panels',(.58,.555,.49),0,.66),
 ('Charcoal coated steel',(.052,.069,.08),.45,.31),
 ('Light gray insulated overhead doors',(.63,.65,.65),.18,.37)]:
    m=bpy.data.materials[name];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*color,1)

glass=bpy.data.materials['Low-iron glazing'];p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs['Base Color'].default_value=(.82,.91,.94,1);p.inputs['Roughness'].default_value=.065
p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.45

# Recalculate surface normals; retain all architectural vertex positions.
for o in bpy.data.collections['Building'].objects:
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
        if o.name.startswith('Roof plane'):
            for p in o.data.polygons:
                if p.normal.z<0:p.flip()
        # Fine highlight bevels only on trim, door framing and canopies.
        if any(q in o.name.lower() for q in ('fascia','jamb','mullion','transom','flashing','canopy |','door head')):
            mod=o.modifiers.get('Presentation edge highlight') or o.modifiers.new('Presentation edge highlight','BEVEL')
            mod.width=.0015;mod.segments=2

# Keep foliage varied and less waxy, with light passing through the leaf cards.
for m in bpy.data.materials:
    if m.name.startswith('Foliage '):
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Roughness'].default_value=.78
        p.inputs['Subsurface Weight'].default_value=.055
        m.diffuse_color=p.inputs['Base Color'].default_value

# One daylight source; neutral daylight with readable metal rib shadows.
sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(38);sky.sun_rotation=math.radians(225);sky.sun_disc=True
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Strength'].default_value=.3
for o in bpy.data.collections['Lights'].objects:
    if o.type=='LIGHT':o.data.energy=0
s.view_settings.exposure=-.7

def camera(name,pos,target,lens):
    o=bpy.data.objects[name];o.location=Vector(pos)*F
    o.rotation_euler=(Vector(target)*F-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;o.data.clip_start=.2;o.data.clip_end=1800
    return o
hero=camera('Hero | storefront and service elevation',(-145,-174,37),(91,26,11),46)
camera('Support | service facade',(76,-250,23),(107,19,12),48)
camera('Support | parcel context',(315,-245,170),(100,31,2),47)
s.camera=hero
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.clip_start=.2;a.spaces.active.clip_end=1800
        a.spaces.active.overlay.show_overlays=False
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.shading.color_type='MATERIAL'

s.render.engine='CYCLES';s.cycles.samples=128;s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.025;s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=8
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='METAL';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='METAL'
    if any(d.type=='METAL' for d in prefs.devices):s.cycles.device='GPU'
except Exception:s.cycles.device='CPU'
s.render.resolution_x=2400;s.render.resolution_y=1500;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8';s.render.film_transparent=False
s.render.filepath=str(ROOT/'output/client-hero.png')
s['phase']='Presentation cleanup; plan-derived geometry preserved'
after=geometry_digest()
assert before==after, 'Architectural geometry unexpectedly changed'
audit={'architectural_geometry_sha256_before':before,'architectural_geometry_sha256_after':after,
       'architectural_geometry_unchanged':before==after,'removed_context_objects':removed,
       'surface_faces':dict(zip(surface_names,map(len,groups))),
       'surface_areas_m2':dict(zip(surface_names,area)),
       'surface_method':'Shared-edge constrained triangulation, mutually exclusive material regions; ground omitted below slab, concrete and road',
       'viewport_clip_m':[.2,1800],'physical_dimensions_added':False,
       'note':'Existing site layout retained as illustrative. Finish palette and small bevels are presentation assumptions.'}
(ROOT/'output/presentation-cleanup-audit.json').write_text(json.dumps(audit,indent=2))
exec((ROOT/'scripts/validate_model.py').read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output/ondrick-672-fuller.blend'))
print('CLEANUP COMPLETE:',len(removed),'context objects removed. Architectural geometry unchanged.')
