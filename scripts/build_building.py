import bpy, math, json, os
from mathutils import Vector
ROOT='/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering'
F=.3048
# Preserve the original scene and create a separate project scene.
scene=bpy.data.scenes.new('Ondrick | 672 Fuller Road')
bpy.context.window.scene=scene
C={}
for name in ['Building','Site','Context','Cameras','Lights','References']:
 c=bpy.data.collections.new(name);scene.collection.children.link(c);C[name]=c
scene.unit_settings.system='IMPERIAL';scene.unit_settings.scale_length=1
scene['project_address']='672 Fuller Road, Chicopee, MA'
scene['placement_status']='Illustrative alignment to MassGIS parcel and aerial; civil site plan unverified'
scene['drawing_floor_datum_ft']=100.
scene['geometry_source']='DWG inches converted to metres; September 15 2026 architectural PDF exterior controls'

def en(obj,prop,value):
 vals=[i.identifier for i in obj.bl_rna.properties[prop].enum_items]
 if value not in vals: raise ValueError((prop,value,vals))
 setattr(obj,prop,value)
def material(name,c,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 n.inputs['Base Color'].default_value=(*c,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 m.diffuse_color=(*c,1);return m
wall=material('Satin warm-gray vertical metal | finish assumed',(.36,.37,.35),.42,.32)
roof=material('Standing seam galvanized charcoal',(.15,.175,.19),.65,.3)
trim=material('Charcoal coated steel',(.08,.10,.105),.55,.3)
white=material('Light gray insulated overhead doors',(.63,.65,.64),.32,.35)
hardie=material('Warm light gray Hardie panels',(.57,.56,.51),0,.6)
concrete=material('Cast concrete',(.43,.43,.40),0,.8)
glass=material('Low-iron glazing',(.58,.72,.78),0,.12)
p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=.96;p.inputs['IOR'].default_value=1.46
interior=material('Interior shadow',(.035,.04,.04),0,.9)

def mesh(name,verts,faces,mat=None,col='Building',feet=True):
 me=bpy.data.meshes.new(name);me.from_pydata([tuple(x*F for x in v) for v in verts] if feet else verts,[],faces);me.update();o=bpy.data.objects.new(name,me);C[col].objects.link(o)
 if mat:o.data.materials.append(mat)
 return o
def box(name,center,dims,mat,col='Building'):
 x,y,z=center;dx,dy,dz=[v/2 for v in dims]
 v=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
 return mesh(name,v,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],mat,col)
def beam(name,a,b,r,mat,col='Building',sides=8):
 a,b=Vector(a),Vector(b);d=b-a;u=d.normalized().cross(Vector((0,0,1)))
 if u.length<.001:u=Vector((1,0,0))
 u.normalize();v=d.normalized().cross(u);vv=[]
 for p in [a,b]:
  for k in range(sides):vv.append(tuple(p+r*(u*math.cos(k*2*math.pi/sides)+v*math.sin(k*2*math.pi/sides))))
 faces=[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 return mesh(name,vv,faces,mat,col)
def pt(face,u,d,z):
 if face=='SW':return (u,-d,z)
 if face=='NW':return (u,75+d,z)
 if face=='SE':return (-d,75-u,z)
 return (216+d,u,z)
def fb(name,face,u,d,z,w,depth,h,mat):
 c=pt(face,u,d,z);dims=(w,depth,h) if face in ['SW','NW'] else (depth,w,h)
 return box(name,c,dims,mat)
def fbeam(name,face,a,b,r,mat):return beam(name,pt(face,*a),pt(face,*b),r,mat)

# Openings from DWG in feet. Last clerestory has sloping head.
OH={'SW':[(27.25,39.25,0,14),(101,113,0,14),(151+1/3,163+1/3,0,14),(196+2/3,208+2/3,0,14)],'NE':[(55+2/3,67+2/3,0,14)]}
PD={'SW':[(41.25,44+7/12,0,7),(115,118+1/3,0,7),(146,149+1/3,0,7),(210+2/3,214,0,7)],'NE':[(69+2/3,73,0,7)]}
WIN={'SW':[(6.5,13.5,3,9),(3.5,16.5,16+5/12,19+5/12)],'SE':[(41,49,0,9),(57,64,3,9),(41,64,16.427,21.37,19.453)]}
openings={face:OH.get(face,[])+PD.get(face,[])+WIN.get(face,[]) for face in ['SW','NW','SE','NE']}
# Clean walls subdivided around real openings, with a sloping gable top.
for face in openings:
 length=216 if face in ['SW','NW'] else 75
 cuts={0.,float(length)}
 for h in openings[face]:cuts.update(h[:2])
 cuts.update([i*.5 for i in range(int(length*2)+1)])
 cuts=sorted(cuts)
 for a,b in zip(cuts[:-1],cuts[1:]):
  if b-a<1e-6:continue
  u=(a+b)/2;top=24 if length==216 else 24+min(u,75-u)/12
  excluded=[]
  for h in openings[face]:
   if h[0]<=u<=h[1]:
    hi=h[3] if len(h)==4 else h[3]+(u-h[0])/(h[1]-h[0])*(h[4]-h[3]);excluded.append((h[2],hi))
  z=0
  for low,high in sorted(excluded)+[(top,top)]:
   if low>z+.001:
    mat=hardie if ((face=='SW' and u<20 and low<=10.01) or (face=='SE' and u>=29+2/3 and low<=10.01)) else wall
    fb(face+' wall',face,u,-.25,(z+low)/2,b-a,.5,low-z,mat)
   z=max(z,high)
 # real geometric panel ribs at 12-inch spacing, interrupted by openings and lower finish
 for i in range(int(length)+1):
  u=min(max(i,.025),length-.025);top=24 if length==216 else 24+min(u,75-u)/12
  low=10 if ((face=='SW' and u<=20) or (face=='SE' and u>=29+2/3)) else .08
  holes=[]
  for h in openings[face]:
   if h[0]-.08<=u<=h[1]+.08:holes.append((h[2]-.04,h[3]+((u-h[0])/(h[1]-h[0])*(h[4]-h[3]) if len(h)>4 else 0)+.04))
  z=low
  for bot,hi in sorted(holes)+[(top,top)]:
   if bot>z:fb(face+' vertical panel rib',face,u,.035,(z+bot)/2,.10,.085,bot-z,wall)
   z=max(z,hi)
# Correctly dimensioned base slab, partitions, roof surface and standing seams.
slab=box('Footprint slab | 216 x 75 ft',(108,37.5,-.30),(216,75,.60),concrete)
for k,(a,b) in enumerate([(0,72),(72,120),(120,168),(168,216)],1):
 o=box('Unit %d | %d x 75 ft'%(k,b-a),((a+b)/2,37.5,-.66),(b-a,75,.02),concrete,'References');o.hide_render=True;o.hide_set(True);o['width_ft']=b-a
for x in [72,120,168]:box('Tenant demising wall',(x,37.5,11.8),(.5,74,23.6),interior)
for y in [0,75]:
 mesh('Roof plane',[(0,y,24),(216,y,24),(216,37.5,27.125),(0,37.5,27.125)],[(0,1,2,3)],roof)
 for i in range(145):
  x=i*1.5;beam('Standing roof seam',(x,y,24.02),(x,37.5,27.145),.055,roof,sides=4)
beam('Continuous ridge cap',(0,37.5,27.14),(216,37.5,27.14),.16,roof,sides=4)
for face in ['SE','NE']:
 fbeam('Gable rake trim',face,(0,.10,24),(37.5,.10,27.125),.12,trim)
 fbeam('Gable rake trim',face,(37.5,.10,27.125),(75,.10,24),.12,trim)
for face in ['SW','NW']:
 fb('Continuous eave gutter',face,108,.22,23.7,216,.42,.48,trim)
 for u in [1,45,90,135,180,215]:
  fbeam('Downspout | nominal 45 ft spacing',face,(u,.4,23.5),(u,.4,.6),.14,trim)
  fbeam('Downspout offset',face,(u,.4,.6),(u,.85,.12),.14,trim)
for face in ['SW','NW']:
 for u in [.16,215.84]:fb('Corner flashing',face,u,.08,12,.32,.06,24,trim)

# Door leaves, trim, sectional panels, tracks and handles.
for face,holes in OH.items():
 for k,(a,b,z,h) in enumerate(holes,1):
  o=fb(face+' OHD %d | clear 12 x 14 ft'%k,face,(a+b)/2,-.12,7,12,.15,14,white);o['opening_width_ft']=12.;o['opening_height_ft']=14.
  for u in [a-.1,b+.1]:fb('Overhead door jamb',face,u,.055,7,.20,.18,14,trim)
  fb('Overhead door head',face,(a+b)/2,.06,14.10,12.4,.18,.20,trim)
  for z in [2,4,6,8,10,12]:fb('Sectional door joint',face,(a+b)/2,-.025,z,11.94,.024,.035,trim)
  for u in [a+.8,b-.8]:fb('Door lift handle',face,u,.05,3.0,.4,.13,.075,trim)
for face,holes in PD.items():
 for k,(a,b,z,h) in enumerate(holes,1):
  fb(face+' Personnel door %d'%k,face,(a+b)/2,-.1,3.5,b-a,.16,7,white)
  for u in [a-.06,b+.06]:fb('Personnel jamb',face,u,.04,3.5,.13,.15,7,trim)
  fb('Personnel door head',face,(a+b)/2,.04,7.04,b-a+.22,.15,.13,trim)
  fb('Door handle',face,b-.4,.11,3.2,.35,.12,.08,trim)
  fb('Door threshold',face,(a+b)/2,.03,.035,b-a,.7,.07,trim)
# Rectangular windows with fine storefront divisions.
def glazing(face,a,b,lo,hi,label,nx=1,nz=1):
 fb(label+' glazing',face,(a+b)/2,-.035,(lo+hi)/2,b-a,.07,hi-lo,glass)
 for u in [a+(b-a)*i/nx for i in range(nx+1)]:fb(label+' mullion',face,u,.018,(lo+hi)/2,.09,.17,hi-lo,trim)
 for z in [lo+(hi-lo)*i/nz for i in range(nz+1)]:fb(label+' transom',face,(a+b)/2,.025,z,b-a,.17,.08,trim)
for face in ['SW','SE']:
 for i,h in enumerate(WIN[face]):
  if len(h)>4 or (face=='SE' and i==0):continue
  a,b,lo,hi=h;glazing(face,a,b,lo,hi,'7 x 6 window' if hi-lo==6 else 'SW clerestory',4 if hi-lo==6 else 8,4 if hi-lo==6 else 2)
# SE entry 8-foot storefront and individual entry leaf, as current elevation.
glazing('SE',41,49,0,9,'SE entry storefront',1,1)
for u in [43.5833,46.5833]:fb('SE storefront door stile','SE',u,.025,3.5,.10,.18,7,trim)
fb('SE storefront door head','SE',45.0833,.025,7,8,.18,.10,trim)
fb('SE entry pull handle','SE',46.3,.14,3.3,.06,.13,1.2,trim)
# Sloping-head glazing, with true shaped glass and framing.
a,b,lo,za,zb=WIN['SE'][2]
poly=[pt('SE',a,-.025,lo),pt('SE',b,-.025,lo),pt('SE',b,-.025,zb),pt('SE',a,-.025,za)]
mesh('SE sloping-head clerestory glazing',poly,[(0,1,2,3)],glass)
for j in range(21):
 u=a+(b-a)*j/20;top=za+(zb-za)*(u-a)/(b-a)
 fb('SE clerestory vertical mullion','SE',u,.04,(lo+top)/2,.075,.16,top-lo,trim)
for z in [lo,17.95,19.26]:
 end=min(b,a+(z-za)/(zb-za)*(b-a)) if z>zb else b
 fbeam('SE clerestory transom','SE',(a,.04,z),(end,.04,z),.045,trim)
fbeam('SE sloping clerestory head','SE',(a,.04,za),(b,.04,zb),.06,trim)
# Hardie lower wall skin, with joints per drawing rather than metal ribs.
for face,a,b in [('SW',0,20),('SE',29+2/3,75)]:
 for z in [3,7,10]:
  spans=[(a,b)]
  for h in openings[face]:
   if h[2]<=z<=h[3]:
    spans=[p for x,y in spans for p in [(x,min(y,h[0])),(max(x,h[1]),y)] if p[1]-p[0]>.001]
  for x,y in spans:fb('Hardie horizontal reveal',face,(x+y)/2,.04,z,y-x,.025,.045,trim)
# Tie-rod canopies; depth 6 ft shown on plan, clear height 10 ft.
for face,a,b in [('SW',0,20),('SE',29+2/3,75)]:
 fb(face+' canopy | documented width',face,(a+b)/2,3,10.75,b-a,6,1.5,roof)
 fb(face+' canopy fascia',face,(a+b)/2,6.03,10.75,b-a,.12,1.5,trim)
 for u in [a+1+(b-a-2)*i/(2 if face=='SW' else 4) for i in range(3 if face=='SW' else 5)]:
  fbeam('Canopy steel tie rod',face,(u,.12,14.5),(u,5.8,11.4),.035,trim)
  fb('Canopy wall anchor',face,u,.15,14.5,.4,.22,.4,trim)
# Import actual DWG plan/elevation edges, retaining unit provenance; hidden from renders.
guides=json.load(open(ROOT+'/references/cad/architectural-guides-feet.json'))
for key in ['plan','sw','se','ne']:
 verts=[];edges=[]
 for path in guides[key]['paths']:
  if key in ['sw','se'] and path['layer'].startswith('AA-') and path['layer']!='AA-B-ELEVATION':continue
  ps=path['points_ft'];start=len(verts)
  for u,v in ps:verts.append((u*F,v*F,-.8*F) if key=='plan' else tuple(t*F for t in pt(key.upper(),u,-.8,v)))
  edges.extend((start+i,start+i+1) for i in range(len(ps)-1))
 me=bpy.data.meshes.new('DWG '+key);me.from_pydata(verts,edges,[]);o=bpy.data.objects.new('DWG reference '+key,me);C['References'].objects.link(o);o.hide_render=True;o.hide_set(True);o['source_units']='inches, converted using 0.0254 metres/inch'
# Camera and daylight suitable for a first dimensional review.
world=bpy.data.worlds.new('Clear late-summer daylight');scene.world=world;world.use_nodes=True
nodes=world.node_tree.nodes;bg=next(n for n in nodes if n.type=='BACKGROUND');sky=nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(34);sky.sun_rotation=math.radians(225);bg.inputs['Strength'].default_value=.35;world.node_tree.links.new(sky.outputs['Color'],bg.inputs['Color'])
def camera(name,pos,target,lens=43,ortho=None):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);C['Cameras'].objects.link(o);o.location=Vector(pos)*F;o.rotation_euler=(Vector(target)*F-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=2000
 if ortho:d.type='ORTHO';d.ortho_scale=ortho*F
 return o
scene.camera=camera('Hero | storefront and service elevation',(-135,-175,72),(87,30,10),45)
camera('Support | service facade',(125,-245,48),(110,23,11),48)
camera('Support | parcel context',(310,-285,230),(95,12,0),44)
camera('Check SW',(108,-300,12),(108,0,12),ortho=240)
camera('Check SE',(-200,37.5,13.5),(0,37.5,13.5),ortho=88)
camera('Check NE',(416,37.5,13.5),(216,37.5,13.5),ortho=88)
camera('Check NW',(108,375,12),(108,75,12),ortho=240)
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
try:scene.render.engine='CYCLES'
except TypeError:pass
if scene.render.engine=='CYCLES':scene.cycles.samples=48;scene.cycles.use_denoising=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  region=area.spaces.active.region_3d;region.view_distance=110;region.view_location=Vector((108,37.5,10))*F;region.view_rotation=scene.camera.rotation_euler.to_quaternion()
scene['phase']='building geometry'
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/output/ondrick-672-fuller.blend')
print('Building created',len(C['Building'].objects),'objects')
bpy.app.driver_namespace['ondrick_build']=globals()
