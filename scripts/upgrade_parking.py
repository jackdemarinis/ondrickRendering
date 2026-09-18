"""Illustrative parking finish upgrade. Architecture and existing bay positions retained."""
import bpy, math, json, hashlib, struct, random
from pathlib import Path
from mathutils import Vector, Matrix
R=Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering');F=.3048
s=bpy.data.scenes['Ondrick | 672 Fuller Road'];bpy.context.window.scene=s
def collection(name):
    c=bpy.data.collections.get(name)
    if not c:c=bpy.data.collections.new(name);s.collection.children.link(c)
    return c
cars=collection('Vehicles | illustrative entourage');site=collection('Parking finish | illustrative')
for o in list(bpy.data.objects):
    if o.get('parking_asset') or o.get('parking_upgrade') or o.name.startswith('Concept parking'):
        bpy.data.objects.remove(o,do_unlink=True)
def digest():
    h=hashlib.sha256()
    for o in sorted(bpy.data.collections['Building'].objects,key=lambda x:x.name):
        h.update(o.name.encode())
        if o.type=='MESH':
            for v in o.data.vertices:h.update(struct.pack('ddd',*(o.matrix_world@v.co)))
    return h.hexdigest()
before=digest()
def mat(name,color,rough=.6,metal=0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    m.diffuse_color=(*color,1);return m
concrete=mat('Parking | pale cast curb',(.52,.51,.47),.8)
paint=mat('Parking | fresh ivory striping',(.78,.77,.70),.73)
mulch=mat('Parking | dark natural mulch',(.035,.025,.014),.95)
joint=mat('Parking | concrete joints',(.18,.175,.16),.95)
def micro(m,scale,distance):
    ns=m.node_tree.nodes;links=m.node_tree.links;p=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    pos=ns.new('ShaderNodeNewGeometry');n=ns.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale
    b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=distance
    links.new(pos.outputs['Position'],n.inputs['Vector']);links.new(n.outputs['Fac'],b.inputs['Height']);links.new(b.outputs['Normal'],p.inputs['Normal'])
micro(concrete,180,.0013);micro(mulch,90,.014)
def mesh(name,v,faces,m):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(F*x for x in p) for p in v],[],faces);me.update()
    o=bpy.data.objects.new(name,me);site.objects.link(o);me.materials.append(m);o['parking_upgrade']=True;return o
def box(name,c,d,m,bevel=0):
    x,y,z=c;a,b,h=[q/2 for q in d]
    v=[(x+i*a,y+j*b,z+k*h) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    o=mesh(name,v,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],m)
    if bevel:
        md=o.modifiers.new('Rounded concrete edges','BEVEL');md.width=bevel*F;md.segments=3
    return o
# Existing row: five 9 x 18 foot illustrative spaces, all retained.
for i in range(6):box('Parking bay divider %02d'%i,(4+9*i,-43,-.270),(.3333,18,.012),paint,.01)
# Back stripe completes the row instead of six disconnected strokes.
box('Parking rear limit stripe',(26.5,-51.85,-.270),(45.333,.3333,.012),paint,.01)
for i in range(5):
    x=8.5+9*i
    # Profiled wheel stop with sloped shoulders, modest rounded edges.
    vv=[(x+xx,-50.25+yy,zz) for yy in [-.32,.32] for xx,zz in [(-3,-.28),(3,-.28),(2.8,.07),(-2.8,.07)]]
    o=mesh('Concrete wheel stop %02d'%(i+1),vv,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],concrete)
    md=o.modifiers.new('Soft precast edges','BEVEL');md.width=.012;md.segments=2
    for dx in [-2,2]:box('Wheel stop fixing',(x+dx,-50.25,.079),(.065,.065,.018),joint,.02)

# A small curbed planting strip gives the parking row a finished edge while
# keeping the existing open aisle between the cars and the building.
def rounded(x0,x1,y0,y1,r):
    pts=[]
    for cx,cy,a in [(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)]:
        for j in range(9):
            th=math.radians(a+j*90/8);pts.append((cx+r*math.cos(th),cy+r*math.sin(th)))
    return pts
outer=rounded(1,52,-62,-52.25,2.5);inner=rounded(1.5,51.5,-61.5,-52.75,2)
n=len(outer);verts=[]
for loop,z in [(outer,-.30),(outer,.22),(inner,.22),(inner,-.30)]:verts.extend([(x,y,z) for x,y in loop])
faces=[]
for i in range(n):
    j=(i+1)%n
    faces.extend([(i,j,n+j,n+i),(n+i,n+j,2*n+j,2*n+i),(2*n+i,2*n+j,3*n+j,3*n+i)])
o=mesh('Continuous rounded curb | parking planting strip',verts,faces,concrete)
md=o.modifiers.new('Curb eased edge','BEVEL');md.width=.014;md.segments=3
mesh('Raised mulch bed | contained within curb',[(x,y,.075) for x,y in inner],[tuple(range(n))],mulch)
for x in [10,19,28,37,46]:
    for y in [-52.50,-61.75]:box('Curb control joint',(x,y,.225),(.028,.47,.009),joint)

# Low clipped foliage reuses existing leaf geometry; no large new trees.
source=next(o for o in bpy.data.collections['Context'].objects if o.name.startswith('Deciduous canopy'))
vs=[source.matrix_world@v.co for v in source.data.vertices]
lo=Vector([min(v[k] for v in vs) for k in range(3)]);hi=Vector([max(v[k] for v in vs) for k in range(3)])
center=(lo+hi)/2
for i,x in enumerate([5.5,13.7,22.2,30.7,39,47.5]):
    o=bpy.data.objects.new('Parking low shrub %02d'%(i+1),source.data);site.objects.link(o);o['parking_upgrade']=True
    # Generic landscape entourage sized to the bed; explicitly not a planting specification.
    dims=Vector((4.2*F,4.2*F,(2.6+(i%2)*.25)*F));sc=Vector([dims[k]/(hi[k]-lo[k]) for k in range(3)])
    dest=Vector((x*F,-57.2*F,.075*F+dims.z/2))
    o.matrix_world=Matrix.Translation(dest)@Matrix.Diagonal((*sc,1))@Matrix.Translation(-center)@source.matrix_world

# Asphalt: visible fine grain, restrained tonal variation, no huge cloudy blotches.
m=bpy.data.materials['Pavement | fine aggregate'];ns=m.node_tree.nodes;lk=m.node_tree.links
bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=.86
pos=next(n for n in ns if n.type=='NEW_GEOMETRY')
fine=ns.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=330;fine.inputs['Detail'].default_value=2
lk.new(pos.outputs['Position'],fine.inputs['Vector'])
rr=ns.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].color=(.021,.026,.030,1);rr.color_ramp.elements[1].color=(.049,.055,.059,1)
lk.new(fine.outputs['Fac'],rr.inputs[0]);lk.new(rr.outputs['Color'],bs.inputs['Base Color'])

# Full-size generic assets with stock geometry; front points along Blender -Y.
spec=[('saloon',(.29,.32,.36),'silver',0),('suv',(.57,.58,.54),'pearl',math.pi),
      ('city-car',(.22,.027,.034),'burgundy',0),('saloon',(.018,.052,.095),'navy',0),
      ('suv',(.060,.07,.075),'graphite',math.pi)]
vehicle_audit=[]
for idx,(kind,color,label,angle) in enumerate(spec):
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(R/f'references/vehicles/{kind}.glb'))
    imported=list(set(bpy.data.objects)-old)
    for o in imported:
        o.animation_data_clear();o['parking_upgrade']=True;o['parking_asset']=kind
        for c in list(o.users_collection):c.objects.unlink(o)
        cars.objects.link(o)
    roots=[o for o in imported if o.parent not in imported]
    root=bpy.data.objects.new('Parked vehicle %d | %s %s'%(idx+1,label,kind),None);cars.objects.link(root);root['parking_upgrade']=True
    for o in roots:o.parent=root
    root.rotation_euler.z=angle
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in imported if o.type=='MESH' for c in o.bound_box]
    low=Vector([min(v[k] for v in pts) for k in range(3)]);high=Vector([max(v[k] for v in pts) for k in range(3)])
    target=Vector(((8.5+idx*9)*F,(-43.05+[.1,-.12,.05,.05,-.1][idx])*F,-.28*F))
    root.location=target-Vector(((low.x+high.x)/2,(low.y+high.y)/2,low.z))
    cm=mat('Vehicle paint | '+label,color,.26,.65)
    p=next(n for n in cm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Coat Weight'].default_value=.45;p.inputs['Coat Roughness'].default_value=.18
    for o in imported:
        if o.type!='MESH':continue
        for polygon in o.data.polygons:polygon.use_smooth=True
        if hasattr(o.data,'set_sharp_from_angle'):o.data.set_sharp_from_angle(angle=math.radians(40))
        md=o.modifiers.new('Vehicle weighted normals','WEIGHTED_NORMAL');md.keep_sharp=True;md.weight=40
        for j,ma in enumerate(o.data.materials):
            if ma and ma.name.startswith('paint'):o.data.materials[j]=cm
            elif ma and ma.use_nodes:
                pp=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
                if pp and ma.name.startswith('light'):pp.inputs['Emission Strength'].default_value=0
                if pp and ma.name.startswith('glass'):
                    pp.inputs['Base Color'].default_value=(.022,.034,.045,1)
                    pp.inputs['Transmission Weight'].default_value=.08
                    pp.inputs['Roughness'].default_value=.16;pp.inputs['Metallic'].default_value=.22
    if label in ('silver','pearl'):
        p.inputs['Metallic'].default_value=.4;p.inputs['Roughness'].default_value=.3
    dims=high-low
    assert dims.x<9*F and dims.y<18*F
    vehicle_audit.append({'bay':idx+1,'asset':kind,'color':label,'dimensions_m':list(dims)})

name='Detail | finished parking and storefront'
cam=bpy.data.objects.get(name)
if not cam:
    data=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,data);bpy.data.collections['Cameras'].objects.link(cam)
cam.location=Vector((-63,-123,33))*F
cam.rotation_euler=(Vector((30,-23,7))*F-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=46;cam.data.clip_start=.2;cam.data.clip_end=1800
after=digest();assert before==after,'Building geometry changed'
expected=json.loads((R/'output/presentation-cleanup-audit.json').read_text())['architectural_geometry_sha256_before']
assert after==expected,'Architecture differs from original verified model'
audit={'building_geometry_unchanged':True,'building_sha256':after,'occupied_bays':5,'existing_bay_size_ft':[9,18],
       'vehicles':vehicle_audit,'curb_height_above_asphalt_ft':.5,'site_note':'Parking, curb, planting and vehicles are illustrative, not civil design or compliance documentation.'}
(R/'output/parking-upgrade-audit.json').write_text(json.dumps(audit,indent=2))
s.frame_set(1);s.camera=bpy.data.objects['Hero | storefront and service elevation']
bpy.ops.wm.save_as_mainfile(filepath=str(R/'output/ondrick-672-fuller.blend'))
print('Parking upgrade saved: five occupied bays, rounded curb/planting strip, unchanged architecture.')
