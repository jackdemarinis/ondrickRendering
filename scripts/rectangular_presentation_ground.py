"""Rectangular presentation lawn; apply through Blender MCP, preserving the building."""
import bpy, json, hashlib, struct
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

ROOT=Path(__file__).resolve().parents[1];F=.3048
s=bpy.data.scenes['Ondrick | 672 Fuller Road'];bpy.context.window.scene=s
bpy.context.view_layer.update()
def building_digest():
    h=hashlib.sha256()
    for o in sorted(bpy.data.collections['Building'].objects,key=lambda o:o.name):
        h.update(o.name.encode())
        if o.type=='MESH':
            for v in o.data.vertices:h.update(struct.pack('ddd',*(o.matrix_world@v.co)))
    return h.hexdigest()
before=building_digest()
backup=ROOT/'output/ondrick-before-rectangular-ground.blend'
if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
x0,x1,y0,y1=-115,375,-145,220
rectangle=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def inside(p,poly):
    x,y=p;result=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:result=not result
    return result
def footprint(o):
    pts=[o.matrix_world@v.co/F for v in o.data.vertices]
    a,b=min(p.x for p in pts),max(p.x for p in pts)
    c,d=min(p.y for p in pts),max(p.y for p in pts)
    return [(a,c),(b,c),(b,d),(a,d)]
# End the presentation road and its centerlines at the rectangular backdrop edge.
# Its width, location, and alignment remain unchanged.
for o in s.objects:
    if o.type=='MESH' and o.name.startswith('Fuller Road'):
        inverse=o.matrix_world.inverted()
        for v in o.data.vertices:
            p=o.matrix_world@v.co;p.y=max(y0*F,min(y1*F,p.y));v.co=inverse@p
        o.data.update()
pave=bpy.data.objects['Paved forecourt and service yard']
pts=[pave.matrix_world@v.co/F for v in pave.data.vertices]
paved_polys=[[(pts[i].x,pts[i].y) for i in face.vertices] for face in pave.data.polygons]
holes=[footprint(o) for o in s.objects if o.type=='MESH' and (o.name.startswith(('Footprint slab','Service door concrete threshold')) or o.name in ('SE entrance concrete apron','SW storefront sidewalk','Fuller Road | observed frontage'))]
vertices=[];edges=[]
for poly in [rectangle]+paved_polys+holes:
    start=len(vertices);vertices.extend(Vector((x*F,y*F)) for x,y in poly)
    edges.extend((start+i,start+(i+1)%len(poly)) for i in range(len(poly)))
v,e,faces,_,_,_=delaunay_2d_cdt(vertices,edges,[],0,.00001)
grass_faces=[]
for face in faces:
    p=sum((v[i] for i in face),Vector((0,0)))/len(face)/F
    if inside(p,rectangle) and not any(inside(p,h) for h in paved_polys+holes):grass_faces.append(face)
def replace_mesh(name,verts,faces,material,collection):
    old=bpy.data.objects.get(name)
    if old:bpy.data.objects.remove(old,do_unlink=True)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(material)
    obj=bpy.data.objects.new(name,mesh);bpy.data.collections[collection].objects.link(obj);return obj
used=sorted({i for face in grass_faces for i in face});remap={old:new for new,old in enumerate(used)}
mat=bpy.data.materials['Dry summer grass verge']
lawn=replace_mesh('Rectangular presentation lawn',[(v[i].x,v[i].y,-.28*F) for i in used],[tuple(remap[i] for i in face) for face in grass_faces],mat,'Site')
lawn['presentation_only']='490 x 365 ft backdrop; not a surveyed parcel boundary'
# Preserve the real parcel-shaped source, but do not render or export it.
parcel=bpy.data.objects['MassGIS parcel surface | 0181-00004'];parcel.hide_render=True;parcel.hide_set(True)
# Render-only ground outside the rectangle. Excluded from the browser export.
outer=2200
bands=[(-outer,x0,-outer,outer),(x1,outer,-outer,outer),(x0,x1,-outer,y0),(x0,x1,y1,outer)]
verts=[];fs=[]
for a,b,c,d in bands:
    k=len(verts);verts.extend([(a*F,c*F,-.28*F),(b*F,c*F,-.28*F),(b*F,d*F,-.28*F),(a*F,d*F,-.28*F)]);fs.append((k,k+1,k+2,k+3))
replace_mesh('Surrounding ground',verts,fs,mat,'Context')
trees=[o for o in s.objects if o.name.startswith('Context deciduous trunk')]
coverage=[]
for tree in trees:
    p=tree.location/F
    covered=any(inside((p.x,p.y),[(v[i].x/F,v[i].y/F) for i in face]) for face in grass_faces)
    coverage.append({'tree':tree.name,'covered_by_lawn':covered})
assert len(trees)==6 and all(t['covered_by_lawn'] for t in coverage)
assert before==building_digest(),'Building geometry changed'
audit={'rectangle_ft':[x0,x1,y0,y1],'size_ft':[x1-x0,y1-y0],'trees':coverage,'building_geometry_unchanged':True,'building_sha256':before,'note':'Presentation backdrop only. Original parcel reference preserved hidden. Road display cropped at rectangle boundary.'}
(ROOT/'output/rectangular-ground-audit.json').write_text(json.dumps(audit,indent=2))
plan=bpy.data.objects['Plan | reference parking layout'];plan.data.ortho_scale=600*F
s.camera=bpy.data.objects['Hero | storefront and service elevation']
s['presentation_ground_revision']='rectangular-v1'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='MATERIAL';area.spaces.active.overlay.show_overlays=False
            area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output/ondrick-672-fuller.blend'))
print('RECTANGULAR GROUND COMPLETE',json.dumps(audit))
