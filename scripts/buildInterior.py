"""Add an auditable CAD-based interior to the existing Ondrick scene.
Run in Blender after opening output/ondrick-672-fuller.blend.
All construction dimensions are feet until mesh creation (0.3048 m/ft).
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector

root = Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering')
feet = .3048
scene = bpy.context.scene
assert scene.name == 'Ondrick | 672 Fuller Road'
source = json.loads((root/'references/cad/interiorGeometry.json').read_text())

def enumSet(owner, prop, value):
    valid = [i.identifier for i in owner.bl_rna.properties[prop].enum_items]
    assert value in valid, (prop, value, valid)
    setattr(owner, prop, value)

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

architecture = collection('interiorArchitecture')
steel = collection('interiorSteelIllustrative')
finishes = collection('interiorFinishesIllustrative')
fixtures = collection('interiorFixturesIllustrative')
lighting = collection('interiorLightingIllustrative')
reference = collection('interiorCadReferences')
cameras = bpy.data.collections['Cameras']

def material(name, color, metal=0, rough=.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    n.inputs['Base Color'].default_value = (*color, 1)
    n.inputs['Metallic'].default_value = metal
    n.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*color, 1)
    return m

white = material('interiorWarmWhiteLinerIllustrative', (.72,.74,.73), .15,.48)
paint = material('interiorOffWhiteWallIllustrative', (.73,.72,.68), 0,.75)
frame = material('interiorLightGraySteelIllustrative', (.53,.56,.58), .5,.35)
zinc = material('interiorGalvanizedSecondarySteelIllustrative', (.43,.49,.53), .7,.37)
dark = material('interiorDoorHardware', (.10,.12,.13), .65,.28)
ceramic = material('interiorWhiteCeramicIllustrative', (.84,.85,.82), 0,.22)
concrete = material('interiorConcreteIllustrative', (.39,.41,.40), 0,.7)
rubber = material('interiorCharcoalWallBaseIllustrative', (.13,.15,.15), 0,.8)
nodes = concrete.node_tree.nodes
n = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
noise = nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 4
bump = nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.12; bump.inputs['Distance'].default_value=.014
concrete.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
concrete.node_tree.links.new(bump.outputs['Normal'],n.inputs['Normal'])

def mesh(name, verts, faces, mat, col, status='Illustrative detail; not dimensioned in supplied architectural sheets'):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(v*feet for v in p) for p in verts],[],faces)
    data.update()
    o = bpy.data.objects.new(name,data); col.objects.link(o)
    if mat: data.materials.append(mat)
    o['dimensionStatus'] = status
    return o

def box(name, center, size, mat=paint, col=architecture, status=None):
    x,y,z=center; a,b,c=[v/2 for v in size]
    verts=[(x+i*a,y+j*b,z+k*c) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    o=mesh(name,verts,[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],mat,col)
    if status:o['dimensionStatus']=status
    return o

def extrude(name, polygon, z0,z1,mat=frame,col=steel,status=None):
    count=len(polygon)
    signed=sum(polygon[i][0]*polygon[(i+1)%count][1]-polygon[(i+1)%count][0]*polygon[i][1] for i in range(count))
    if signed<0:polygon=list(reversed(polygon))
    verts=[(x,y,z) for z in [z0,z1] for x,y in polygon]
    faces=[tuple(range(count-1,-1,-1)),tuple(range(count,2*count))]+[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    o=mesh(name,verts,faces,mat,col)
    if status:o['dimensionStatus']=status
    return o

def beam(name,a,b,r,mat=zinc,col=steel,sides=12):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((0,0,1)))
    if u.length<.01:u=Vector((1,0,0))
    u.normalize();v=d.cross(u)
    vertices=[tuple(p+r*(u*math.cos(i*2*math.pi/sides)+v*math.sin(i*2*math.pi/sides))) for p in [a,b] for i in range(sides)]
    return mesh(name,vertices,[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)],mat,col)

def strip(name,a,b,width,depth,mat=zinc,col=steel):
    a,b=Vector(a),Vector(b);d=b-a
    o=box(name,(0,0,0),(width,depth,d.length),mat,col)
    # box vertices are in world units; here they are centered at the origin.
    o.location=(a+b)*feet/2
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o

def camera(name,position,target,lens=24,ortho=None):
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);cameras.objects.link(o)
    o.location=Vector(position)*feet;o.rotation_euler=(Vector(target)*feet-o.location).to_track_quat('-Z','Y').to_euler()
    data.lens=lens;data.clip_start=.03;data.clip_end=1000
    if ortho:enumSet(data,'type','ORTHO');data.ortho_scale=ortho*feet
    return o

# Record the existing building envelope before changing interior faces.
def bounds(o):
    ps=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [[min(v[i] for v in ps)/feet for i in range(3)],[max(v[i] for v in ps)/feet for i in range(3)]]

baseline={o.name:bounds(o) for o in scene.objects if ' OHD ' in o.name or o.name.startswith(('Roof plane','Footprint slab'))}
(root/'output/interiorBaseline.json').write_text(json.dumps(baseline,indent=2))

# The existing exterior used 6-inch walls; DWG outlines show 5 inches.
# Move only interior vertices, preserving every exterior face/opening.
for o in list(scene.objects):
    if o.type!='MESH':continue
    face=o.name[:2]
    if o.name.startswith(tuple(f+' wall' for f in ['SW','NW','SE','NE'])):
        axis=1 if face in ['SW','NW'] else 0
        old={'SW':.5,'NW':74.5,'SE':.5,'NE':215.5}[face]
        new={'SW':5/12,'NW':75-5/12,'SE':5/12,'NE':216-5/12}[face]
        for v in o.data.vertices:
            if abs(v.co[axis]/feet-old)<.001:v.co[axis]=new*feet
        o.data.materials.append(white); idx=len(o.data.materials)-1
        for p in o.data.polygons:
            if all(abs(o.data.vertices[i].co[axis]/feet-new)<.001 for i in p.vertices):p.material_index=idx
        o['interiorUpdate']='Inside face corrected to 5-inch CAD wall thickness; exterior preserved'
    if o.name.startswith('Footprint slab'):
        o.data.materials.append(concrete)
        for p in o.data.polygons:
            if p.normal.z>.5:p.material_index=len(o.data.materials)-1

# Preserve old simplified tenant partitions as hidden references.
for o in list(scene.objects):
    if o.name.startswith('Tenant demising wall'):
        o.hide_render=True;o.hide_set(True)
        o['supersededBy']='interiorArchitecture: CAD five-inch demising walls'

for x,handle in [(72,1879481),(120,1879480),(168,1879479)]:
    # Roof underside closes each unit. Height is an explicit illustrative full-height interpretation.
    profile=[(5/12,0),(75-5/12,0),(75-5/12,24-5/144),(37.5,27.125),(5/12,24-5/144)]
    verts=[(xx,y,z) for xx in [x-2.5/12,x+2.5/12] for y,z in profile]
    o=mesh('tenantWall'+str(x),verts,[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],white,architecture,'CAD XY and five-inch thickness; full-height roof closure illustrative')
    o['cadHandle']=handle

# All 24 plan column profiles are retained at their native XY coordinates.
for i,c in enumerate(source['columns']):
    ps=c['pointsFt'];cy=sum(p[1] for p in ps)/len(ps)
    height=23.125 if cy<2 or cy>73 else 23.125+min(cy,75-cy)/12
    o=extrude('cadColumn'+str(i+1).zfill(2),ps,0,height,status='Exact DWG plan profile and XY; vertical extrusion height illustrative')
    o['cadHandle']=c['handle']

# Built-up rigid-frame rafters: the structural grid is exact; member sizing is illustrative.
def rafter(x,y0,y1,top0,top1,depth0,depth1,index):
    width=.8554;flange=.07;web=.045
    for label,t0,t1,b0,b1,w in [
        ('web',top0-flange,top1-flange,top0-depth0+flange,top1-depth1+flange,web),
        ('topFlange',top0,top1,top0-flange,top1-flange,width),
        ('bottomFlange',top0-depth0+flange,top1-depth1+flange,top0-depth0,top1-depth1,width)]:
        verts=[(xx,y,z) for xx in [x-w/2,x+w/2] for y,z in [(y0,b0),(y1,b1),(y1,t1),(y0,t0)]]
        mesh('rigidFrame'+str(index)+label,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],frame,steel)

for index,x in enumerate([.87,24,48,72,96,120,144,168,192,215.05],1):
    rafter(x,.85,37.5,23.20,26.30,2.1,1.12,index)
    rafter(x,37.5,74.15,26.30,23.20,1.12,2.1,index)
    for y in [.87,74.13]:
        box('frameBasePlate',(x,y,.065),(1.25,1.45,.13),frame,steel)

# Continuous cold-formed Z purlins with real web/flange geometry.
for j,y in enumerate([.9,5,10,15,20,25,30,35,40,45,50,55,60,65,70,74.1]):
    z=24+min(y,75-y)/12-.44
    box('roofPurlinWeb'+str(j),(108,y,z),(215,.025,.70),zinc,steel)
    box('roofPurlinTopFlange'+str(j),(108,y+.10,z+.35),(215,.22,.025),zinc,steel)
    box('roofPurlinLowerFlange'+str(j),(108,y-.10,z-.35),(215,.22,.025),zinc,steel)

# White roof underside, placed beneath existing weathering surface.
for side,y in enumerate([0,75]):
    mesh('roofInteriorLiner'+str(side),[(0,y,23.99),(216,y,23.99),(216,37.5,27.115),(0,37.5,27.115)],[(3,2,1,0)] if y==0 else [(0,1,2,3)],white,finishes)

# Girts and shallow panel ribs follow openings exactly; their profiles/spacing are illustrative.
openings={'SW':[(27.25,39.25,0,14),(101,113,0,14),(151+1/3,163+1/3,0,14),(196+2/3,208+2/3,0,14),(41.25,44+7/12,0,7),(115,118+1/3,0,7),(146,149+1/3,0,7),(210+2/3,214,0,7),(6.5,13.5,3,9),(3.5,16.5,16+5/12,19+5/12)],'NW':[],'SE':[(26,34,0,9),(11,18,3,9),(11,34,16.427,21.37)],'NE':[(55+2/3,67+2/3,0,14),(69+2/3,73,0,7)]}
def wallBox(name,side,u,z,length,depth,height,offset,mat=white):
    if side in ['SW','NW']:
        return box(name,(u,offset if side=='SW' else 75-offset,z),(length,depth,height),mat,finishes)
    return box(name,(offset if side=='SE' else 216-offset,u,z),(depth,length,height),mat,finishes)

for side in openings:
    length=216 if side in ['SW','NW'] else 75
    for z in [4.5,9.5,14.75,19.75,23.4]:
        spans=[(.6,length-.6)]
        for a,b,lo,hi in openings[side]:
            if lo-.4<=z<=hi+.4:
                spans=[r for l,h in spans for r in [(l,min(h,a-.2)),(max(l,b+.2),h)] if r[1]-r[0]>.01]
        for a,b in spans:
            wallBox('wallGirtWeb',side,(a+b)/2,z,b-a,.024,.5,.62,zinc)
            for dz,off in [(-.25,.73),(.25,.51)]:wallBox('wallGirtFlange',side,(a+b)/2,z+dz,b-a,.25,.025,off,zinc)
    for u in range(1,length):
        top=24 if length==216 else 24+min(u,75-u)/12
        spans=[(.08,top-.10)]
        for a,b,lo,hi in openings[side]:
            if a-.08<u<b+.08:spans=[r for l,h in spans for r in [(l,min(h,lo)),(max(l,hi),h)] if r[1]-r[0]>.01]
        for lo,hi in spans:wallBox('interiorPanelRib',side,u,(lo+hi)/2,.07,.035,hi-lo,.44)

# Bracing bays are identified on A1.2. Rod size and connections illustrative.
for a,b in [(48,72),(168,192)]:
    for y in [.92,74.08]:
        beam('sidewallLateralBrace',(a+.6,y,.7),(b-.6,y,22.5),.03)
        beam('sidewallLateralBrace',(a+.6,y,22.5),(b-.6,y,.7),.03)

# Overhead door hardware at the five existing openings.
for o in list(scene.objects):
    if ' OHD ' not in o.name:continue
    lo,hi=bounds(o);side=o.name[:2];axis=0 if side=='SW' else 1
    a,b=lo[axis],hi[axis]
    for u in [a-.18,b+.18]:
        wallBox('overheadDoorVerticalTrack',side,u,7.3,.10,.18,14.6,.85,zinc)
        if side=='SW':strip('overheadDoorHorizontalTrack',(u,.85,14.65),(u,14.8,14.65),.12,.18)
        else:strip('overheadDoorHorizontalTrack',(215.15,u,14.65),(201.2,u,14.65),.12,.18)
    for z in [2,4,6,8,10,12]:wallBox('overheadDoorInteriorStiffener',side,(a+b)/2,z,b-a-.1,.10,.09,.24,zinc)

# CAD light-block XY locations. Mount height and lighting output are illustrative.
emissive=material('interiorLightDiffuser',(1,.94,.84),0,.32)
bsdf=next(n for n in emissive.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bsdf.inputs['Emission Color'].default_value=(1,.94,.85,1);bsdf.inputs['Emission Strength'].default_value=3
for i,r in enumerate(source['lights']):
    if r['blockHandle']!=1972319:continue
    x,y=r['positionFt'];z=20.3
    o=box('cadLightHousing'+str(i),(x,y,z),(2,2,.22),frame,lighting,'DWG lighting block XY and nominal 2x2 plan size; mounting elevation/output illustrative')
    o['cadHandle']=r['handle']
    box('lightDiffuser'+str(i),(x,y,z-.13),(1.85,1.85,.04),emissive,lighting)
    data=bpy.data.lights.new('interiorArea'+str(i),'AREA')
    data.energy=120;data.color=(1,.95,.87);data.size=1.7*feet
    light=bpy.data.objects.new('interiorArea'+str(i),data);lighting.objects.link(light);light.location=(x*feet,y*feet,(z-.17)*feet)

camera('interiorUnit1',(61,8,6),(24,63,11),22)
camera('interiorUnit2',(111,7,6),(90,66,10),22)
camera('interiorUnit3',(155,7,6),(138,66,10),22)
camera('interiorUnit4',(205,8,6),(180,65,10),22)
camera('interiorPlan',(108,37.5,260),(108,37.5,0),ortho=238)
scene.camera=bpy.data.objects['interiorUnit1']
scene['interiorDimensionPolicy']='Use CAD XY geometry; flag conflicting room labels. Undocumented vertical/component details illustrative, authorized by user.'
scene['interiorSource']='A1.2 9-15-26, A2.1 9-15-26, decoded original DWG, user screenshot, Nucor framing/secondary-framing references'
scene['interiorSteelNote']='Not an engineered steel design. Exact grid and CAD column plan profiles; illustrative rafter/purlin/girt sizes and vertical details.'
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.cycles.samples=32;scene.cycles.use_denoising=True
bpy.context.view_layer.update()
print('Interior shell built',len(scene.objects),'objects')
bpy.app.driver_namespace['interiorBuild']=globals()
