"""Reference-led perimeter parking and six scattered trees; run in saved scene."""
import bpy, math, json, hashlib, struct, ast, random
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

ROOT = Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering')
F = .3048
s = bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.window.scene = s
bpy.context.view_layer.update()

def digest():
    h = hashlib.sha256()
    for o in sorted(bpy.data.collections['Building'].objects, key=lambda x:x.name):
        h.update(o.name.encode())
        if o.type == 'MESH':
            for v in o.data.vertices:
                h.update(struct.pack('ddd', *(o.matrix_world @ v.co)))
    return h.hexdigest()

before = digest()
backup = ROOT/'output/ondrick-before-reference-parking.blend'
if not backup.exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(backup), copy=True)
tree_count_before = sum(o.name.startswith('Deciduous canopy') for o in s.objects)
for o in list(bpy.data.objects):
    if ((o.get('parking_upgrade') and not o.get('parking_asset') and not o.name.startswith('Parked vehicle'))
        or o.get('reference_parking')
        or o.name.startswith(('Context deciduous trunk', 'Context branch', 'Deciduous canopy'))):
        bpy.data.objects.remove(o, do_unlink=True)

def mesh(name, verts, faces, material, coll='Site'):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x*F for x in p) for p in verts], [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.data.collections[coll].objects.link(o)
    if material: me.materials.append(material)
    o['reference_parking'] = True
    return o

def box(name, center, dims, material):
    x,y,z = center
    a,b,c = [d/2 for d in dims]
    return mesh(name, [(x+i*a,y+j*b,z+k*c) for i,j,k in
        [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]],
        [(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)], material)

def line(name, a, b, width, material, z=-.265):
    d = Vector((b[0]-a[0], b[1]-a[1]))
    n = Vector((-d.y,d.x)).normalized()*width/2
    return mesh(name, [(a[0]+n.x,a[1]+n.y,z),(a[0]-n.x,a[1]-n.y,z),
        (b[0]-n.x,b[1]-n.y,z),(b[0]+n.x,b[1]+n.y,z)], [(0,1,2,3)], material)

def inside(p, poly):
    x,y = p; result = False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            result = not result
    return result

def footprint(o):
    vs = [o.matrix_world @ v.co / F for v in o.data.vertices]
    x0,x1 = min(v.x for v in vs), max(v.x for v in vs)
    y0,y1 = min(v.y for v in vs), max(v.y for v in vs)
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

# Rectangular paving, with a single broad road entrance on the lower left.
entrance_curve=[(-21-18*math.sin(math.radians(j*90/12)), -76+18*math.cos(math.radians(j*90/12))) for j in range(13)]
pave = list(reversed(entrance_curve))+[(278,-58),(278,138),(-35,138),(-35,-10),(-39,-10)]
parcel = [(x-35,y-155) for x,y in json.loads((ROOT/'references/site/site-transform.json').read_text())['parcel_local_ft'][:-1]]
outer = [(-2200,-2200),(2200,-2200),(2200,2200),(-2200,2200)]
holes = [footprint(o) for o in s.objects if o.type=='MESH' and
    (o.name.startswith(('Footprint slab','Service door concrete threshold')) or
    o.name in ('SE entrance concrete apron','SW storefront sidewalk','Fuller Road | observed frontage'))]
polys = [outer,parcel,pave]+holes
verts=[]; edges=[]
for poly in polys:
    start=len(verts)
    verts += [Vector((x*F,y*F)) for x,y in poly]
    edges += [(start+i,start+(i+1)%len(poly)) for i in range(len(poly))]
v,e,faces,_,_,_ = delaunay_2d_cdt(verts,edges,[],0,.00001)
groups=[[],[],[]]
for face in faces:
    p=sum((v[i] for i in face),Vector((0,0)))/len(face)/F
    if any(inside(p,h) for h in holes): continue
    groups[0 if inside(p,pave) else 1 if inside(p,parcel) else 2].append(face)
names=['Paved forecourt and service yard','MassGIS parcel surface | 0181-00004','Surrounding ground']
for name in names+['East work apron']:
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
mats=[bpy.data.materials[x] for x in ['Pavement | fine aggregate','Dry summer grass verge','Dry summer grass verge']]
for name,fs,m in zip(names,groups,mats):
    used=sorted({i for f in fs for i in f}); remap={old:new for new,old in enumerate(used)}
    mesh(name,[(v[i].x/F,v[i].y/F,-.28) for i in used],
        [tuple(remap[i] for i in f) for f in fs],m,'Context' if name=='Surrounding ground' else 'Site')
# Retained empty named object supports the existing presentation renderer.
mesh('East work apron',[],[],mats[1])

paint=bpy.data.materials['Parking | fresh ivory striping']
concrete=bpy.data.materials['Parking | pale cast curb']
# Restrained charcoal asphalt with subtle world-scale variation.
m=mats[0]; ns=m.node_tree.nodes; lk=m.node_tree.links
bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
pos=next(n for n in ns if n.type=='NEW_GEOMETRY')
noise=ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.24
ramp=ns.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.014,.019,.024,1)
ramp.color_ramp.elements[1].color=(.027,.034,.04,1)
lk.new(pos.outputs['Position'],noise.inputs['Vector'])
lk.new(noise.outputs['Fac'],ramp.inputs[0]); lk.new(ramp.outputs['Color'],bs.inputs['Base Color'])
m.diffuse_color=(.022,.028,.034,1)

# Perimeter curb runs continuously around three sides and returns to the road.
path=[(-35,-10),(-35,138),(278,138),(278,-58)]+entrance_curve
for i,(a,b) in enumerate(zip(path,path[1:])):
    d=Vector((b[0]-a[0],b[1]-a[1])); n=Vector((-d.y,d.x)).normalized()*.34
    vv=[(p[0]+sign*n.x,p[1]+sign*n.y,z) for z in [-.30,.22] for p in [a,b] for sign in [-1,1]]
    o=mesh('Perimeter concrete curb %02d'%i,vv,[(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)],concrete)
    mod=o.modifiers.new('Soft curb edge','BEVEL'); mod.width=.012; mod.segments=2

# Regular 9 x 18 foot bays; corners remain hatched circulation buffers.
for i in range(29):
    x=4+9*i
    line('North parking divider %02d'%i,(x,119.6),(x,137.6),.29,paint)
for i in range(28):
    x=13+9*i
    line('South parking divider %02d'%i,(x,-57.6),(x,-39.6),.29,paint)
for i in range(18):
    y=-36+9*i
    line('East parking divider %02d'%i,(259.6,y),(277.6,y),.29,paint)
for y0,y1 in [(-57.6,-36),(117,137.6)]:
    x0,x1=259.6,277.6
    rect=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for a,b in zip(rect,rect[1:]+rect[:1]): line('Corner hatch boundary',a,b,.29,paint)
    for c in range(-20,25,4):
        # y-y0 = x-x0 + c, clipped to rectangle.
        lo=max(0,-c); hi=min(x1-x0,y1-y0-c)
        if hi>lo: line('Corner diagonal hatch',(x0+lo,y0+lo+c),(x0+hi,y0+hi+c),.23,paint)

# Reuse three existing full-scale cars, distributed like the reference.
roots=sorted([o for o in s.objects if o.name.startswith('Parked vehicle')],key=lambda o:o.name)
car=lambda number:next(o for o in roots if o.name.startswith('Parked vehicle %d |'%number))
spec=[(car(1),(107.5,-48.5),0),(car(3),(268.5,22.5),math.pi/2),(car(4),(107.5,128.5),math.pi)]
keep={r.name for r,_,_ in spec}
for root in roots:
    if root.name not in keep:
        for child in list(root.children_recursive): bpy.data.objects.remove(child,do_unlink=True)
        bpy.data.objects.remove(root,do_unlink=True)
for root,xy,angle in spec:
    root.location=(0,0,0); root.rotation_euler.z=angle
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in root.children_recursive if o.type=='MESH' for c in o.bound_box]
    low=Vector([min(v[k] for v in pts) for k in range(3)])
    high=Vector([max(v[k] for v in pts) for k in range(3)])
    root.location=Vector((xy[0]*F,xy[1]*F,-.28*F))-Vector(((low.x+high.x)/2,(low.y+high.y)/2,low.z))

# Six individual trees, with varying heights and ample space between crowns.
def beam(name,a,b,r,material,coll='Context',segments=8):
    a,b=Vector(a)*F,Vector(b)*F
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=r*F,depth=(b-a).length,location=(a+b)/2)
    o=bpy.context.object; o.name=name
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    for c in list(o.users_collection): c.objects.unlink(o)
    bpy.data.collections[coll].objects.link(o); o.data.materials.append(material)
    o['reference_parking']=True
    return o
bark=bpy.data.materials['Tree bark']
leaves=[bpy.data.materials['Foliage %d'%i] for i in range(5)]
tree_ast=next(n for n in ast.parse((ROOT/'scripts/build_site.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='tree')
exec(compile(ast.Module(body=[tree_ast],type_ignores=[]),'tree generator','exec'))
positions=[(-15,163,30),(89,173,35),(229,162,32),(309,103,37),(313,0,31),(195,-90,29)]
for i,(x,y,h) in enumerate(positions): tree(x,y,h,902+i)
for o in s.objects:
    if o.name.startswith('Deciduous canopy'):
        vs=o.data.vertices
        for i in range(0,len(vs),5):
            p=(vs[i].co+vs[i+2].co)/2
            for j in range(5): vs[i+j].co=p+(vs[i+j].co-p)*2.8
        o.data.update()

def camera(name,loc,target,lens=47,ortho=None):
    o=bpy.data.objects.get(name)
    if not o:
        o=bpy.data.objects.new(name,bpy.data.cameras.new(name)); bpy.data.collections['Cameras'].objects.link(o)
    o.location=Vector(loc)*F
    o.rotation_euler=(Vector(target)*F-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens; o.data.clip_end=1800
    if ortho: o.data.type='ORTHO'; o.data.ortho_scale=ortho*F
    return o
camera('Support | parcel context',(365,-370,330),(112,35,0),43)
camera('Detail | finished parking and storefront',(-80,-145,58),(65,-4,9),43)
camera('Plan | reference parking layout',(120,39,600),(120,39,0),ortho=450)
bpy.context.view_layer.update()
after=digest()
assert before==after,'Building geometry changed'
assert sum(o.name.startswith('Deciduous canopy') for o in s.objects)==6
s['phase']='Reference-led perimeter parking; six dispersed trees'
s.camera=bpy.data.objects['Support | parcel context']
audit={'building_geometry_unchanged':before==after,'building_sha256':after,
       'trees_before':tree_count_before,'trees_after':6,'tree_positions_ft':positions,
       'occupied_spaces':3,'perimeter_rows':3,'nominal_space_size_ft':[9,18],
       'note':'Visual layout follows the user image, superseding prior aerial-informed paving. Illustrative, not a civil site plan.'}
(ROOT/'output/reference-parking-audit.json').write_text(json.dumps(audit,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output/ondrick-672-fuller.blend'))
print('REFERENCE PARKING COMPLETE',json.dumps(audit),flush=True)
