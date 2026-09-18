"""Finish interiors using recovered CAD walls. Run after buildInterior.py."""
import bpy,math,json
from mathutils import Vector
g=bpy.app.driver_namespace['interiorBuild']
globals().update({k:v for k,v in g.items() if not k.startswith('__')})

wallHeight=10.0  # User-authorized illustrative height; no interior elevations supplied.
doorHeight=7.0
wallThickness=5/12
roomWalls=[]
def wallRect(name,x0,x1,y0,y1,handle,z0=0,z1=wallHeight):
    o=box(name,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),paint,architecture,'Exact CAD wall XY; 10-foot room-wall/7-foot door heights illustrative')
    o['cadHandle']=handle
    if z0==0:roomWalls.append(o)
    return o

# All wall face coordinates below come directly from recovered DWG proxy polylines.
wallRect('mechanicalEastWall',9+9.5/12,10+2.5/12,65+2.5/12,74+7/12,1879482)
wallRect('mechanicalFrontWest',5/12,5.799922815507216,64+9.5/12,65+2.5/12,1879483)
wallRect('mechanicalFrontEast',9.13325614884055,10+2.5/12,64+9.5/12,65+2.5/12,1879483)
wallRect('mechanicalDoorHeader',5.799922815507216,9.13325614884055,64+9.5/12,65+2.5/12,1879483,7,10)

wallRect('unit1BathEast',18.479166666667272,18.89583333333394,65.22033994736012,74.58333333333333,1879847)
wallRect('unit1BathFrontWest',10.208333333333334,11.300039370564567,64.80367328069376,65.22033994736042,1879612)
wallRect('unit1BathFrontEast',14.6333727038979,18.89583333333394,64.80367328069345,65.22033994736012,1879612)
wallRect('unit1BathHeader',11.300039370564567,14.6333727038979,64.80367328069376,65.22033994736042,1879612,7,10)
wallRect('unit1BathRearFurring',10.208333333333334,18.479166666667272,74.19791666666667,74.58333333333333,2006498)

for unit,x0,x1,handle in [(2,111.83333333333364,112.2500000000003,2006500),(3,127.83333333333273,128.2499999999994,2006507)]:
    wallRect('unit'+str(unit)+'BathSideFront',x0,x1,65.92708333333242,69.7728772961018,handle)
    wallRect('unit'+str(unit)+'BathSideBack',x0,x1,73.10621062943513,74.58333333333333,handle)
    wallRect('unit'+str(unit)+'BathHeader',x0,x1,69.7728772961018,73.10621062943513,handle,7,10)
wallRect('unit2BathFront',111.83333333333333,119.79166666666667,65.51041666666576,65.92708333333242,2006506)
wallRect('unit3BathFront',120.20833333333333,128.2499999999994,65.51041666666576,65.92708333333242,2006513)
wallRect('unit2BathRearFurring',112.25,119.79166666666667,74.19791666666667,74.58333333333333,2007054)
wallRect('unit3BathRearFurring',120.20833333333333,127.83333333333273,74.19791666666667,74.58333333333333,2007054)

wallRect('unit4BathFront',168.20833333333334,176.2499999999994,65.89583333333212,66.31249999999879,1880579)
wallRect('unit4BathEastFront',175.8333333333329,176.24999999999955,66.31249999999879,70.15829396276847,1880344)
wallRect('unit4BathEastBack',175.83333333333272,176.2499999999994,73.4916272961018,74.58333333333303,1880344)
wallRect('unit4BathHeader',175.8333333333329,176.24999999999955,70.15829396276847,73.4916272961018,1880344,7,10)

rooms=[
    ('mechanicalRoom',(5/12,9.791666666666666,65.20833333333333,74.58333333333333),'10 x 10 nominal plan label'),
    ('unit1Bathroom',(10.208333333333334,18.479166666667272,65.22033994736042,74.19791666666667),'9 x 7.5 and 60 SF label conflicts with CAD'),
    ('unit2Bathroom',(112.2500000000003,119.79166666666667,65.92708333333242,74.19791666666667),'8.25 x 7.5 and 60 SF label conflicts with CAD'),
    ('unit3Bathroom',(120.20833333333333,127.83333333333273,65.92708333333242,74.19791666666667),'8.25 x 7.5 and 60 SF label conflicts with CAD'),
    ('unit4Bathroom',(168.20833333333334,175.83333333333272,66.31249999999879,74.58333333333303),'8.25 x 7.5 and 60 SF label conflicts with CAD')]
for name,(x0,x1,y0,y1),label in rooms:
    o=box(name+'Floor',((x0+x1)/2,(y0+y1)/2,.008),(x1-x0,y1-y0,.016),concrete,architecture,'CAD interior wall-face extents including rear furring; floor finish illustrative')
    o['roomLabelInDrawing']=label;o['clearDimensionsFt']=[x1-x0,y1-y0]
    box(name+'Ceiling',((x0+x1)/2,(y0+y1)/2,10.08),(x1-x0,y1-y0,.16),paint,finishes)

# Doors occupy the actual CAD rough openings; frame section and leaf height illustrative.
def door(name,axis,a,b,fixed):
    width=b-a;mid=(a+b)/2
    if axis=='x':
        box(name,(mid,fixed,3.5),(width-.16,.14,6.98),white,fixtures)
        for u in [a+.035,b-.035]:box(name+'Jamb',(u,fixed,3.5),(.07,.42,7),dark,fixtures)
        box(name+'Head',(mid,fixed,7.035),(width,.42,.07),dark,fixtures)
        box(name+'Lever',(a+.6,fixed-.15,3.15),(.30,.16,.055),dark,fixtures)
    else:
        box(name,(fixed,mid,3.5),(.14,width-.16,6.98),white,fixtures)
        for u in [a+.035,b-.035]:box(name+'Jamb',(fixed,u,3.5),(.42,.07,7),dark,fixtures)
        box(name+'Head',(fixed,mid,7.035),(.42,width,.07),dark,fixtures)
        box(name+'Lever',(fixed+.15,a+.6,3.15),(.16,.3,.055),dark,fixtures)
door('mechanicalDoor','x',5.799922815507216,9.13325614884055,65)
door('unit1BathDoor','x',11.300039370564567,14.6333727038979,65.012006614027)
door('unit2BathDoor','y',69.7728772961018,73.10621062943513,112.041666666667)
door('unit3BathDoor','y',69.7728772961018,73.10621062943513,128.041666666667)
door('unit4BathDoor','y',70.15829396276847,73.4916272961018,176.041666666667)

# Plumbing fixture plan origins/rotation are from native DWG blocks.
# 3D porcelain/hardware profiles and vertical dimensions are illustrative.
def fixturePoint(r,xx,yy,z):
    xx*=r['scale'][0];yy*=r['scale'][1];ang=r['rotation'];x,y=r['positionFt']
    return (x+(xx*math.cos(ang)-yy*math.sin(ang))/12,y+(xx*math.sin(ang)+yy*math.cos(ang))/12,z)
def localBox(name,r,c,d,mat=ceramic):
    center=fixturePoint(r,c[0],c[1],c[2])
    o=box(name,(0,0,0),d,mat,fixtures)
    o.location=Vector(center)*feet;o.rotation_euler.z=r['rotation']
    o['cadHandle']=r['handle'];o['dimensionStatus']='DWG block origin/orientation; 3D component sizes/heights illustrative'
    return o
def ellipsoid(name,center,scale,mat=ceramic):
    verts=[];faces=[];rings=12;segments=24
    for j in range(rings+1):
        v=-math.pi/2+j*math.pi/rings
        for i in range(segments):
            t=i*2*math.pi/segments
            verts.append((center[0]+scale[0]*math.cos(v)*math.cos(t),center[1]+scale[1]*math.cos(v)*math.sin(t),center[2]+scale[2]*math.sin(v)))
    for j in range(rings):
        for i in range(segments):faces.append((j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i))
    o=mesh(name,verts,faces,mat,fixtures)
    for p in o.data.polygons:p.use_smooth=True
    return o
for i,r in enumerate(source['fixtures']):
    block=r['blockHandle'];sign=-1 if block in [1973574,1973500] else 1
    if block in [1973207,1973574]:
        localBox('bathToiletTank'+str(i),r,(sign*4.5,18,1.9),(.65,1.4,1.15))
        pos=fixturePoint(r,sign*18,18,1.12)
        rot=r['rotation'];sc=(.94,.63,.42) if abs(math.sin(rot))<.5 else (.63,.94,.42)
        ellipsoid('bathToiletBowl'+str(i),pos,sc)
        ellipsoid('bathToiletPedestal'+str(i),(pos[0],pos[1],.56),(.40,.4,.56))
        ellipsoid('bathToiletSeat'+str(i),(pos[0],pos[1],1.48),(sc[0]*.91,sc[1]*.92,.065))
    if block in [1973306,1973500]:
        localBox('bathSinkCounter'+str(i),r,(sign*10.5,-22.5,2.8),(1.75,3.75,.16))
        pos=fixturePoint(r,sign*11.48646325,-22.5,2.86)
        ellipsoid('bathSinkBasin'+str(i),pos,(.60,.70,.12),zinc)
        a=fixturePoint(r,sign*3.75,-22.5,2.82);b=(a[0],a[1],3.27)
        beam('bathFaucet'+str(i),a,b,.033,dark,fixtures)
    if block in [1973315,1973863]:
        # Existing grab bar paths: 36-inch long parallel to corresponding wall.
        if block==1973315:a,b=(-1.5,7.75),(-1.5,41.25)
        else:a,b=(-7.75,1.5),(-41.25,1.5)
        beam('bathGrabBar'+str(i),fixturePoint(r,*a,2.9),fixturePoint(r,*b,2.9),.052,zinc,fixtures)

# Simplified sprinkler riser at the drawn mechanical-room location.
beam('mechanicalSprinklerRiser',(1.06,67.04,.1),(1.06,67.04,8.8),.12,zinc,fixtures)
beam('mechanicalRiserBranch',(1.06,67.04,7.6),(1.06,69.6,7.6),.10,zinc,fixtures)
box('mechanicalEquipmentPlaceholder',(6.947,73.065,3.0),(5.19,2.19,6),frame,fixtures,'Plan equipment footprint read from A1.2; equipment type, height and detailing illustrative')

# Four square plumbing basins outside the bathrooms, as drawn on A1.2.
# Native P-Flor-Fixt footprint retained; floor-basin height/type illustrative.
for i,(x0,x1,y0,y1) in enumerate([(16.50942956467452,18.50945629674713,62.76194066299195,64.76194066299225),(117.79163993459406,119.79166666666667,63.51041666666515,65.51041666666545),(120.20833333333333,122.20836006540594,63.51041666666515,65.51041666666545),(168.20833333333334,170.20836006540594,63.895833333331815,65.89583333333212)],1):
    status='Exact P-Flor-Fixt CAD plan footprint; service-basin type and vertical dimensions illustrative'
    box('serviceBasinBase'+str(i),((x0+x1)/2,(y0+y1)/2,.10),(x1-x0,y1-y0,.2),ceramic,fixtures,status)
    for x in [x0+.07,x1-.07]:box('serviceBasinSide'+str(i),(x,(y0+y1)/2,.52),(.14,y1-y0,.85),ceramic,fixtures,status)
    for y in [y0+.07,y1-.07]:box('serviceBasinRim'+str(i),((x0+x1)/2,y,.52),(x1-x0-.28,.14,.85),ceramic,fixtures,status)
    beam('serviceBasinTap'+str(i),((x0+x1)/2,y1-.09,2.2),((x0+x1)/2,y1-.40,2.2),.035,zinc,fixtures)

# Future bathrooms remain reference-only; no speculative finished rooms.
for name,x0,x1 in [('futureBathUnit1',63.75,71.79),('futureBathUnit2',72.21,80.25)]:
    o=box(name,((x0+x1)/2,70.05,.025),(x1-x0,8.3,.05),None,reference,'A1.2 future-bath reference only; approximate extent, not constructed')
    o.hide_render=True;o.hide_set(True)

# Saved review cameras. Roof removal for plan image is performed only in the render helper.
camera('interiorBathroomDetail',(22,55,16),(12,70,3.5),35)
scene.camera=bpy.data.objects['interiorUnit1']
scene.view_settings.exposure=0
notes='''INTERIOR MODEL — SEPTEMBER 18, 2026
CAD wall XY and column plan profiles were extracted from the supplied DWG, including proxy graphics.
The 216 x 75 ft envelope, 24 ft structural grids, 72/48/48/48 ft tenant divisions, 24 ft eaves and 27.125 ft ridge are preserved.
Tenant and room wall thicknesses are 5 inches as drawn in CAD; exterior inner faces corrected from the previous illustrative 6 inches.
Room labels conflict with wall geometry. Modeled wall faces follow CAD; see interiorValidation.json for actual measured extents.
Unit 1 bath label: 9 x 7.5 ft / 60 SF (both geometry and arithmetic conflict).
Units 2–4 bath labels: 8.25 x 7.5 ft / 60 SF (61.875 SF arithmetically; CAD differs slightly).
Mechanical room label 10 x 10 is nominal, not 10 x 10 clear.
ILLUSTRATIVE: room wall/ceiling height 10 ft, door height 7 ft; full-height tenant separation; structural member heights/rafter sizes, purlin/girt sizes/spacing, bracing diameter/connections, finishes, fixture shapes/heights, light mounting/output, overhead-door hardware and mechanical equipment/riser details.
Fixtures and light blocks retain CAD plan placement. Future baths are reference-only.
Style reference: user screenshot and Nucor Building Systems framing/secondary-framing documentation. Not a Nucor engineered design.
https://www.nucorbuildingsystems.com/products/framing-systems/
https://www.nucorbuildingsystems.com/wp-content/uploads/2019/01/04_03.pdf
'''
txt=bpy.data.texts.new('interiorModelNotes');txt.write(notes)
(root/'output/interiorModelNotes.md').write_text(notes)
bpy.context.view_layer.update()
print('Interior rooms completed:',len(roomWalls),'wall segments;',len(scene.objects),'scene objects')
bpy.app.driver_namespace['interiorRooms']=globals()
