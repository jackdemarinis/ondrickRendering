import bpy,json
from mathutils import Vector
from pathlib import Path
F=.3048;ROOT=Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering');s=bpy.context.scene
bpy.context.view_layer.update()
def bounds(o):
 v=[o.matrix_world@Vector(p) for p in o.bound_box]
 return [[min(p[i] for p in v)/F for i in range(3)],[max(p[i] for p in v)/F for i in range(3)]]
def dims(o):
 a,b=bounds(o);return [round(b[i]-a[i],5) for i in range(3)]
slab=next(o for o in s.objects if o.name.startswith('Footprint slab'))
roofs=[o for o in s.objects if o.name.startswith('Roof plane')]
ridge=max(bounds(o)[1][2] for o in roofs);eave=min(bounds(o)[0][2] for o in roofs)
units=[o for o in s.objects if o.name.startswith('Unit ')];doors=[o for o in s.objects if ' OHD ' in o.name]
results={'footprint_ft':dims(slab)[:2],'footprint_sqft':round(dims(slab)[0]*dims(slab)[1],2),'floor_datum_ft':100,'eave_above_floor_ft':eave,'ridge_above_floor_ft':ridge,'eave_datum_ft':100+eave,'ridge_datum_ft':100+ridge,'unit_widths_ft':[dims(o)[0] for o in sorted(units,key=lambda o:o.name)],'overhead_doors':[{'name':o.name,'width_ft':dims(o)[0 if o.name.startswith('SW') else 1],'height_ft':dims(o)[2]} for o in doors],'collection_object_counts':{c.name:len(c.objects) for c in s.collection.children},'site_status':'Mapped parcel confirmed; placement, bearings, setbacks and civil design unverified.','sketchup_status':'No supported importer available; SKP geometry not validated.'}
assert all(abs(a-b)<.001 for a,b in zip(results['footprint_ft'],[216,75]))
assert abs(eave-24)<.001 and abs(ridge-27.125)<.001
assert all(abs(a-b)<.001 for a,b in zip(results['unit_widths_ft'],[72,48,48,48]))
assert len(doors)==5 and all(abs(d['width_ft']-12)<.001 and abs(d['height_ft']-14)<.001 for d in results['overhead_doors'])
(ROOT/'output/model-measurements.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
