import bpy,math,json
from mathutils import Vector
ROOT='/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering';s=bpy.context.scene;F=.3048
sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY');sky.sky_type='HOSEK_WILKIE';sky.sun_direction=Vector((-.45,-.7,.62)).normalized();sky.turbidity=2.6;sky.ground_albedo=.2
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Strength'].default_value=.45
sun=bpy.data.lights.new('Late-summer sun','SUN');sun.energy=3.;sun.angle=math.radians(1.4);o=bpy.data.objects.new('Late-summer sun',sun);bpy.data.collections['Lights'].objects.link(o);o.rotation_euler=Vector((.45,.7,-.62)).to_track_quat('-Z','Y').to_euler()
s.view_settings.exposure=-.3
# Extend ground past the visible horizon, preserving the bounded site polygon.
o=bpy.data.objects['Surrounding ground'];o.scale.x=30;o.scale.y=30
# Enlarge varied foliage cards around their own centers to create full summer crowns.
for o in bpy.data.collections['Context'].objects:
 if o.name.startswith('Deciduous canopy'):
  vs=o.data.vertices
  for i in range(0,len(vs),5):
   p=(vs[i].co+vs[i+2].co)/2
   for j in range(5):vs[i+j].co=p+(vs[i+j].co-p)*2.8
  o.data.update()
# More neutral material tones; specification not supplied.
for name,color in [('Satin warm-gray vertical metal | finish assumed',(.22,.235,.23)),('Standing seam galvanized charcoal',(.12,.14,.15)),('Warm light gray Hardie panels',(.48,.47,.42)),('Pavement | fine aggregate',(.045,.048,.049)),('Dry summer grass verge',(.065,.10,.035))]:
 m=bpy.data.materials[name];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1)
# Move the hero in and reduce elevation for a more natural architectural photograph.
cam=bpy.data.objects['Hero | storefront and service elevation'];cam.location=Vector((-124,-153,53))*F;cam.rotation_euler=(Vector((87,24,10))*F-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=42
s.camera=cam
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.overlay.show_overlays=False
  area.spaces.active.region_3d.view_perspective='CAMERA'
s.render.resolution_x=1400;s.render.resolution_y=875;s.cycles.samples=48;s.render.filepath=ROOT+'/output/draft-hero-refined.png'
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/output/ondrick-672-fuller.blend')
def run():
 bpy.ops.render.render(write_still=True)
 return None
bpy.app.timers.register(run,first_interval=1)
print('Refined draft queued')
