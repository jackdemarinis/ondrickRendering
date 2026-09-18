import bpy,json
s=bpy.data.scenes['Ondrick | 672 Fuller Road'];bpy.context.window.scene=s
print('WEB_SCENE',json.dumps({'collections':[(c.name,len(c.objects)) for c in bpy.data.collections], 'meshes':len([o for o in s.objects if o.type=='MESH']), 'vertices':sum(len(o.data.vertices) for o in s.objects if o.type=='MESH'),'cameras':[(o.name,list(o.location)) for o in s.objects if o.type=='CAMERA'],'materials':[(m.name,list(m.diffuse_color)) for m in bpy.data.materials]}))
