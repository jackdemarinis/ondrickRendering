"""Visual QA corrections after the first review render."""
import bpy, math
from mathutils import Vector
from pathlib import Path
ROOT=Path('/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering')
s=bpy.data.scenes['Ondrick | 672 Fuller Road'];bpy.context.window.scene=s
s.view_settings.exposure=-1.35
looks=[i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items]
for look in looks:
    if 'Medium High Contrast' in look:s.view_settings.look=look;break
for name,color in [('Satin warm-gray vertical metal | finish assumed',(.20,.23,.245)),
                   ('Standing seam galvanized charcoal',(.075,.095,.115))]:
    m=bpy.data.materials[name];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);m.diffuse_color=(*color,1)
m=bpy.data.materials['Pavement | fine aggregate']
r=next(n for n in m.node_tree.nodes if n.type=='VALTORGB')
r.color_ramp.elements[0].color=(.025,.030,.035,1)
r.color_ramp.elements[1].color=(.034,.039,.045,1)
m.diffuse_color=(.03,.035,.04,1)
# Thickened leaf coverage within existing crowns; no new planting positions.
for o in bpy.data.collections['Context'].objects:
    if o.name.startswith('Deciduous canopy') and not o.get('leaf_density_refined'):
        me=o.data
        old=[v.co.copy() for v in me.vertices]
        verts=[tuple(v) for v in old];faces=[tuple(f.vertices) for f in me.polygons]
        mi=[f.material_index for f in me.polygons]
        for i in range(0,len(old)-4,5):
            c=(old[i]+old[i+2])/2
            u=(old[i+2]-old[i])*.42
            vv=Vector((0,0,max((old[i+3]-old[i+1]).length*.42,.025)))
            k=len(verts);verts.extend([tuple(c-u),tuple(c-vv),tuple(c+u),tuple(c+vv)])
            faces.extend([(k,k+1,k+2),(k,k+2,k+3)]);mi.extend([me.polygons[(i//5)*4].material_index]*2)
        mats=list(me.materials);new=bpy.data.meshes.new(me.name+' denser leaves');new.from_pydata(verts,[],faces);new.update()
        for m in mats:new.materials.append(m)
        for f,k in zip(new.polygons,mi):f.material_index=k
        o.data=new;o['leaf_density_refined']=True

def cam(name,pos,target,lens):
    o=bpy.data.objects[name];o.location=Vector(pos)*.3048
    o.rotation_euler=(Vector(target)*.3048-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
cam('Hero | storefront and service elevation',(-145,-158,33),(91,25,11),47)
cam('Support | service facade',(108,-335,28),(108,15,12),45)
cam('Support | parcel context',(335,-270,175),(104,32,3),47)
s.camera=bpy.data.objects['Hero | storefront and service elevation']
s.render.resolution_x=2400;s.render.resolution_y=1350
s.cycles.device='CPU'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output/ondrick-672-fuller.blend'))
print('Visual QA corrections saved',flush=True)
