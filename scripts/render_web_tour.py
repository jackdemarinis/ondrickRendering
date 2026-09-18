"""Ten-second gentle exterior camera move; independent of the source scene."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
s=bpy.data.scenes['Ondrick | 672 Fuller Road'];bpy.context.window.scene=s
s.render.engine='CYCLES'
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    s.cycles.device='GPU'
except Exception:s.cycles.device='CPU'
s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.fps=24
s.frame_start=1;s.frame_end=240
cam=s.camera=bpy.data.objects['Hero | storefront and service elevation'];cam.data.lens=43
folder=ROOT/'output/web-tour-frames-rectangular';folder.mkdir(exist_ok=True)
frames=[1,120,240] if '--check' in sys.argv else range(1,241)
for f in frames:
    path=folder/f'{f:04d}.png'
    if path.exists() and '--check' not in sys.argv:continue
    t=(f-1)/239;t=t*t*(3-2*t)
    target=Vector((100*.3048,20*.3048,10*.3048))
    angle=math.radians(-143+55*t);radius=97
    cam.location=target+Vector((math.cos(angle)*radius,math.sin(angle)*radius,11+8*t))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    s.frame_set(f);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    print('TOUR FRAME',f,flush=True)
