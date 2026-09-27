"""Temporary material batches for faster camera-only renders; preserve source objects."""
import bpy
from mathutils import Vector

def batchRenderGeometry(scene):
    groups = {}; originals = {}; batches = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    allowed = {'Building', 'Site', 'Context', 'Vehicles | illustrative entourage',
               'interiorArchitecture', 'interiorSteelIllustrative', 'interiorFinishesIllustrative',
               'interiorFixturesIllustrative', 'interiorLightingIllustrative'}
    try:
        for obj in list(scene.objects):
            if obj.type != 'MESH' or obj.hide_render or not any(c.name in allowed for c in obj.users_collection): continue
            evaluated = obj.evaluated_get(depsgraph); mesh = evaluated.to_mesh(); mesh.calc_loop_triangles()
            normalMatrix = obj.matrix_world.to_3x3().inverted().transposed()
            points = [tuple(obj.matrix_world @ v.co) for v in mesh.vertices]
            normals = [tuple((normalMatrix @ n.vector).normalized()) for n in mesh.corner_normals]
            for tri in mesh.loop_triangles:
                material = mesh.materials[tri.material_index] if tri.material_index < len(mesh.materials) else None
                # Evaluated meshes expose runtime material copies; batches must use
                # persistent originals so palette changes cannot invalidate their shaders.
                if material: material = bpy.data.materials[material.name]
                group = groups.setdefault(material, {'vertices': [], 'faces': [], 'normals': []})
                start = len(group['vertices'])
                group['vertices'].extend(points[index] for index in tri.vertices)
                group['faces'].append((start, start + 1, start + 2))
                group['normals'].extend(normals[index] for index in tri.loops)
            evaluated.to_mesh_clear()
            originals[obj] = obj.hide_render
        for material, group in groups.items():
            mesh = bpy.data.meshes.new('tourRenderBatch')
            mesh.from_pydata(group['vertices'], [], group['faces']); mesh.update()
            mesh.normals_split_custom_set(group['normals'])
            if material: mesh.materials.append(material)
            obj = bpy.data.objects.new('tourRenderBatch', mesh); scene.collection.objects.link(obj)
            batches.append(obj)
        for obj in originals: obj.hide_render = True
        bpy.context.view_layer.update()
    except Exception:
        for obj, hidden in originals.items(): obj.hide_render = hidden
        for obj in batches:
            mesh = obj.data; bpy.data.objects.remove(obj, do_unlink=True); bpy.data.meshes.remove(mesh)
        raise
    def restore():
        for obj, hidden in originals.items(): obj.hide_render = hidden
        for obj in batches:
            mesh = obj.data; bpy.data.objects.remove(obj, do_unlink=True); bpy.data.meshes.remove(mesh)
        bpy.context.view_layer.update()
    print(f'Temporary render batches: {len(originals)} objects -> {len(batches)} batches')
    return restore
