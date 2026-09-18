import bpy,math
from mathutils import Vector
g=bpy.app.driver_namespace['interiorBuild'];globals().update({k:v for k,v in g.items() if not k.startswith('__')})
# Add suspension wires to the warehouse fixtures.
for r in source['lights']:
    if r['blockHandle']!=1972319:continue
    x,y=r['positionFt']
    for dx in [-.72,.72]:beam('lightSuspension',(x+dx,y,20.42),(x+dx,y,24+min(y,75-y)/12-.8),.009,zinc,lighting,6)

# Five local room lights, preserving their CAD block XY locations.
for i,r in enumerate(source['lights']):
    if r['blockHandle']==1972319:continue
    x,y=r['positionFt']
    box('roomLight'+str(i),(x,y,9.89),(1.5,1.5,.10),bpy.data.materials['interiorLightDiffuser'],lighting)
    data=bpy.data.lights.new('roomArea'+str(i),'AREA');data.energy=35;data.size=.45
    o=bpy.data.objects.new('roomArea'+str(i),data);lighting.objects.link(o);o.location=(x*feet,y*feet,9.8*feet)

# Plan scene links the same model objects without altering main-scene visibility.
cut=bpy.data.scenes.new('interiorCutaway')
cut.world=scene.world
cut.unit_settings.system=scene.unit_settings.system;cut.unit_settings.scale_length=1
cut['purpose']='Roof-off interior review using the same native model geometry; ceiling and overhead steel omitted for visibility'
cut.camera=bpy.data.objects['interiorPlan']
cut.collection.objects.link(cut.camera)
omit=('Roof plane','Standing roof seam','Continuous ridge cap','Gable rake trim','roofInteriorLiner','roofPurlin','rigidFrame','lightSuspension')
keepCols=['Building','interiorArchitecture','interiorSteelIllustrative','interiorFinishesIllustrative','interiorFixturesIllustrative']
for colName in keepCols:
    for o in bpy.data.collections[colName].objects:
        if o.hide_render or o.name.startswith(omit) or o.name.endswith('Ceiling'):continue
        cut.collection.objects.link(o)
for o in bpy.data.collections['Lights'].objects:cut.collection.objects.link(o)
# Labels are in this scene only; warehouse interior remains free of annotations.
for i,(x,width) in enumerate([(36,72),(96,48),(144,48),(192,48)],1):
    text=bpy.data.curves.new('unitPlanLabel'+str(i),'FONT')
    text.body=f'UNIT {i}\n{width}\u2032 \u00d7 75\u2032';text.size=3.4*feet
    enumSet(text,'align_x','CENTER')
    o=bpy.data.objects.new('unitPlanLabel'+str(i),text);cut.collection.objects.link(o);o.location=(x*feet,37.5*feet,.06*feet);text.materials.append(dark)
try:cut.render.engine='CYCLES'
except TypeError:pass
cut.cycles.samples=32;cut.cycles.use_denoising=True
cut.render.resolution_x=2000;cut.render.resolution_y=950;cut.render.resolution_percentage=100
cut.view_settings.view_transform=scene.view_settings.view_transform;cut.view_settings.exposure=-.5
enumSet(cut.render.image_settings,'file_format','PNG')
scene.camera=bpy.data.objects['interiorUnit1']
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        enumSet(area.spaces.active.region_3d,'view_perspective','CAMERA')
        area.spaces.active.overlay.show_overlays=False
bpy.context.view_layer.update()
exec(compile((root/'scripts/validateInterior.py').read_text(),'validateInterior.py','exec'))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'output/ondrick-672-fuller.blend'))
print('Saved updated main model with interiorCutaway review scene')
