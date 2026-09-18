import bpy,json,math
from pathlib import Path
from mathutils import Vector
root=Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering');feet=.3048
scene=bpy.data.scenes['Ondrick | 672 Fuller Road']
bpy.context.view_layer.update()
def bounds(o):
    vs=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [[min(v[i] for v in vs)/feet for i in range(3)],[max(v[i] for v in vs)/feet for i in range(3)]]
baseline=json.loads((root/'output/interiorBaseline.json').read_text())
delta=max(abs(a-b) for name,old in baseline.items() for p,q in zip(bounds(scene.objects[name]),old) for a,b in zip(p,q))
assert delta<.0001,('Exterior envelope/opening changed',delta)
source=json.loads((root/'references/cad/interiorGeometry.json').read_text())
cols=[o for o in scene.objects if o.name.startswith('cadColumn')]
assert len(cols)==24
maxColumnError=0
for c in source['columns']:
    o=next(o for o in cols if o['cadHandle']==c['handle'])
    for p in c['pointsFt']:
        err=min(math.dist(p,[v.co.x/feet,v.co.y/feet]) for v in o.data.vertices)
        maxColumnError=max(maxColumnError,err)
assert maxColumnError<.0001
walls={}
for x in [72,120,168]:
    o=scene.objects['tenantWall'+str(x)];lo,hi=bounds(o)
    assert abs((lo[0]+hi[0])/2-x)<.0001 and abs(hi[0]-lo[0]-5/12)<.0001
    walls[str(x)]={'centerlineFt':(lo[0]+hi[0])/2,'thicknessInches':(hi[0]-lo[0])*12,'roofClosureIllustrative':True}
rooms=[]
for name in ['mechanicalRoom','unit1Bathroom','unit2Bathroom','unit3Bathroom','unit4Bathroom']:
    o=scene.objects[name+'Floor'];lo,hi=bounds(o);d=[hi[i]-lo[i] for i in range(2)]
    expected=list(o['clearDimensionsFt'])
    assert max(abs(x-y) for x,y in zip(d,expected))<.0001
    rooms.append({'room':name,'clearXYFeet':d,'clearFloorAreaSqFt':d[0]*d[1],'drawingLabel':o['roomLabelInDrawing'],'geometryControlsOverConflictingLabel':True})
wallObjects=[o for o in scene.objects if o.name.startswith(('mechanicalEastWall','mechanicalFront','unit1BathEast','unit1BathFront','unit2BathSide','unit2BathFront','unit3BathSide','unit3BathFront','unit4BathFront','unit4BathEast'))]
assert len(wallObjects)==15,len(wallObjects)
for o in wallObjects:
    assert 'cadHandle' in o
lights=[o for o in scene.objects if o.name.startswith('cadLightHousing')]
assert len(lights)==40
maxLightError=0
for o in lights:
    r=next(r for r in source['lights'] if r['handle']==o['cadHandle'])
    lo,hi=bounds(o);center=[(lo[i]+hi[i])/2 for i in range(2)]
    maxLightError=max(maxLightError,math.dist(center,r['positionFt']))
assert maxLightError<.0001
guides=json.loads((root/'references/cad/architectural-guides-feet.json').read_text())['plan']['paths']
maxBasinError=0
for i,(left,right) in enumerate([(0,30),(110,120),(120,130),(160,180)],1):
    points=[v for p in guides if p['layer']=='P-Flor-Fixt' for v in p['points_ft'] if left<v[0]<right]
    lo,hi=bounds(scene.objects['serviceBasinBase'+str(i)])
    for axis in [0,1]:
        maxBasinError=max(maxBasinError,abs(lo[axis]-min(p[axis] for p in points)),abs(hi[axis]-max(p[axis] for p in points)))
assert maxBasinError<.0001
result={'status':'passed','feetToMeters':feet,'unchangedEnvelopeAndOverheadDoorsMaxErrorFt':delta,'footprintFeet':[216,75],'tenantWidthsFeet':[72,48,48,48],'eaveHeightFeet':24,'ridgeHeightFeet':27.125,'cadColumns':len(cols),'maxCadColumnPlanErrorFt':maxColumnError,'cadLightLocations':len(lights),'maxCadLightPositionErrorFt':maxLightError,'demisingWalls':walls,'rooms':rooms,'bathroomCount':4,'mechanicalRoomCount':1,'futureBathsConstructed':0,'limitations':'CAD drawn walls control over conflicting room labels. Undocumented member sizes/vertical details/finishes are illustrative. See interiorModelNotes.md and Blender text block.'}
result['externalBathroomBasinCount']=4
result['maxCadBasinFootprintErrorFt']=maxBasinError
(root/'output/interiorValidation.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
