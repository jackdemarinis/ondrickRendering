# Run after build_building.py in the same Blender context.
import bpy, math, random, json
from mathutils import Vector
ROOT='/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering'
random.seed(672)
# Functions are retained by the project script, or can be restored without rerunning geometry.
F=.3048;scene=bpy.context.scene
C={name:bpy.data.collections[name] for name in ['Building','Site','Context','Cameras','Lights','References']}

def texture(mat,scale,strength,distance):
 ns=mat.node_tree.nodes;bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');n=ns.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
 b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=distance;mat.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);mat.node_tree.links.new(b.outputs['Normal'],bs.inputs['Normal'])
asphalt=material('Pavement | fine aggregate',(.075,.081,.079),0,.86);texture(asphalt,90,.35,.028)
oldasphalt=material('Existing pavement | weathered',(.145,.15,.135),0,.94);texture(oldasphalt,46,.5,.04)
grass=material('Dry summer grass verge',(.13,.18,.07),0,.95);texture(grass,28,.8,.1)
gravel=material('Compacted gravel work area',(.23,.22,.18),0,.98);texture(gravel,55,.6,.05)
stripe=material('Painted pavement markings',(.73,.72,.64),0,.8)
bark=material('Tree bark',(.10,.072,.042),0,1)
leaves=[material('Foliage %d'%i,c,0,.85) for i,c in enumerate([(.07,.135,.038),(.10,.18,.06),(.15,.21,.06),(.08,.145,.065),(.18,.22,.075)])]
texture(concrete,75,.3,.015)
# Lower Hardie wall areas: native panel meshes segmented around openings.
for face,aa,bb in [('SW',0,20),('SE',29+2/3,75)]:
 cuts=sorted({aa,bb}|{max(aa,min(bb,h[k])) for h in openings[face] for k in [0,1]})
 for a,b in zip(cuts[:-1],cuts[1:]):
  if b-a<.001:continue
  u=(a+b)/2;holes=[(h[2],min(10,h[3])) for h in openings[face] if h[0]<u<h[1] and h[2]<10];z=0
  for lo,hi in sorted(holes)+[(10,10)]:
   if lo>z:fb('Hardie finish panel',face,u,.016,(z+lo)/2,b-a,.025,lo-z,hardie)
   z=max(z,hi)
# Ground uses the actual GIS polygon; landscape edge retains its irregular rear shape.
t=json.load(open(ROOT+'/references/site/site-transform.json'));poly=[(x-35,y-155,-.40) for x,y in t['parcel_local_ft'][:-1]]
mesh('MassGIS parcel surface | 0181-00004',poly,[tuple(range(len(poly)))],gravel,'Site')
box('Surrounding ground',(100,30,-.75),(1500,1500,.5),grass,'Context')
# Aerial-informed paved envelope and accesses, all positions illustrative.
pave=[(-35,-119),(-35,119),(0,125),(178,125),(260,90),(276,-53),(200,-103),(100,-116)]
mesh('Paved forecourt and service yard',[(x,y,-.28) for x,y in pave],[tuple(range(len(pave)))],asphalt,'Site')
# Existing larger east open apron, visible in aerial, retained as compacted work area.
mesh('East work apron',[(x,y,-.29) for x,y in [(-25,125),(145,125),(150,172),(-25,172)]],[(0,1,2,3)],oldasphalt,'Site')
# Fuller Road and its narrow verge, aligned with observed frontage.
box('Fuller Road | observed frontage',(-61,30,-.32),(44,850,.18),oldasphalt,'Context')
for xx in [-60.5,-61.5]:box('Fuller Road double centerline',(xx,30,-.219),(.28,850,.018),stripe,'Context')
# Concrete public approach and delivery thresholds.
box('SE entrance concrete apron',(-4,23,-.12),(8,46,.24),concrete,'Site')
box('SW storefront sidewalk',(10,-4,-.12),(20,8,.24),concrete,'Site')
for a,b,_,_ in OH['SW']:box('Service door concrete threshold',((a+b)/2,-1.2,-.16),(12.4,2.4,.20),concrete,'Site')
# Compact illustrative customer parking, leaving the service lane open.
for i in range(6):
 x=4+i*9
 box('Concept parking stripe',(x,-43,-.26),(.30,18,.035),stripe,'Site')
for i in range(5):
 x=8.5+i*9
 box('Concept parking wheel stop',(x,-50,-.04),(6,.7,.40),concrete,'Site')
# Existing west industrial building - traced approximate massing, status unresolved.
box('Existing western building | approximate aerial massing',(44,-102,7),(122,35,14),hardie,'Context')
box('Existing western pale roof',(44,-102,14.1),(124,37,.4),white,'Context')
for x in [-10,15,40,65,90]:box('Existing west generic window',(x,-84.4,8),(6,.12,3),glass,'Context')
# Restrained distant DPW massing along northeast, dimensions estimated from aerial only.
box('DPW context mass | aerial estimate',(225,236,11),(120,105,22),hardie,'Context')
box('DPW pale roof | context',(225,236,22.2),(123,108,.6),white,'Context')
# Southern industrial context across Fuller Road, outside the main hero crop.
box('Across-road industrial mass | aerial estimate',(-140,15,9),(72,110,18),hardie,'Context')
box('Across-road industrial roof',(-140,15,18.2),(75,113,.5),roof,'Context')
# Keep the GIS outline inspectable without presenting it as a constructed curb.
for i,a in enumerate(poly):
 b=poly[(i+1)%len(poly)];o=beam('GIS boundary reference',a,b,.10,trim,'References');o.hide_render=True;o.hide_set(True)
# Broadleaf trees with explicit branches and individually varied leaf geometry.
# Group foliage per tree, avoiding thousands of Blender objects.
def tree(x,y,h,seed):
 rng=random.Random(seed);trunk=h*.48
 beam('Context deciduous trunk',(x,y,-.5),(x+.4,y,trunk),h*.012,bark,'Context')
 vv=[];ff=[];mi=[]
 for j in range(13):
  ang=rng.random()*math.tau;rad=rng.uniform(.05,.20)*h
  cx=x+math.cos(ang)*rad;cy=y+math.sin(ang)*rad;cz=h*rng.uniform(.57,.89)
  beam('Context branch',(x,y,trunk*.75),(cx,cy,cz),h*.004,bark,'Context',6)
  rr=h*rng.uniform(.095,.145)
  for k in range(300):
   th=rng.random()*math.tau;zz=rng.uniform(-1,1);r=rr*rng.random()**(1/3);s=math.sqrt(1-zz*zz)
   p=Vector((cx+r*s*math.cos(th),cy+r*s*math.sin(th),cz+r*zz*.8))
   u=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.5,.5))).normalized()*rng.uniform(.16,.32)
   v=Vector((-u.y,u.x,rng.uniform(-.14,.14)))*.55
   n=len(vv);vv.extend([tuple(p-u),tuple(p-v),tuple(p+u),tuple(p+v),tuple(p+Vector((0,0,.06)))])
   ff.extend([(n,n+1,n+4),(n+1,n+2,n+4),(n+2,n+3,n+4),(n+3,n,n+4)]);mi.extend([rng.randrange(len(leaves))]*4)
 o=mesh('Deciduous canopy | context',vv,ff,None,'Context')
 for m in leaves:o.data.materials.append(m)
 for f,k in zip(o.data.polygons,mi):f.material_index=k
# Wooded rear / east edge observed in aerial. No ornamental landscape islands.
locs=[(280+i*5,-70+i*17) for i in range(14)]+[(20+i*20,184+random.uniform(-4,10)) for i in range(13)]+[(360+i*20,130+random.uniform(-40,50)) for i in range(9)]
for i,(x,y) in enumerate(locs):tree(x,y,random.uniform(31,49),672+i)
# Sparse grass tufts at rear edge and road verge.
verts=[];faces=[]
for i in range(3500):
 x=random.uniform(-27,290);y=random.choice([random.uniform(173,184),random.uniform(-148,-135)])
 z=-.38;n=len(verts);height=random.uniform(.12,.65);w=.055
 verts.extend([(x-w,y,z),(x+w,y,z),(x+random.uniform(-.12,.12),y+.03,z+height)]);faces.append((n,n+1,n+2))
mesh('Natural verge grass tufts',verts,faces,grass,'Site')
# Light fittings kept small and subordinate; locations are illustrative.
for x in [48,121,173,214]:
 fb('Assumed compact service wall light','SW',x,.35,9.5,.75,.8,.25,trim)
# Image-friendly exposure and draft camera framing.
scene.view_settings.exposure=-.5
scene.render.resolution_x=1600;scene.render.resolution_y=1000
scene['phase']='complete exterior, illustrative parcel placement'
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/output/ondrick-672-fuller.blend')
print('Site complete. objects:',len(scene.objects))
