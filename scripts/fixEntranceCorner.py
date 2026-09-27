"""Miter the entrance wall joint and replace crossed ribs with one corner trim."""
import bpy
import bmesh
import json
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
scene = bpy.data.scenes['Ondrick | 672 Fuller Road']
feet = .3048
if not scene.get('entranceCornerMitered'):
    # The original boxes overlap over their full height at x=y=0.
    # Split both on the same diagonal so each occupies one side of the joint.
    for name, keepPositive in [('SW wall', True), ('SE wall.209', False)]:
        obj = scene.objects[name]
        mesh = bmesh.new(); mesh.from_mesh(obj.data)
        normal = obj.matrix_world.to_3x3().transposed() @ Vector((1, -1, 0))
        bmesh.ops.bisect_plane(mesh, geom=list(mesh.verts) + list(mesh.edges) + list(mesh.faces),
            plane_co=obj.matrix_world.inverted() @ Vector((0, 0, 0)), plane_no=normal,
            dist=.000001, clear_inner=keepPositive, clear_outer=not keepPositive)
        mesh.to_mesh(obj.data); mesh.free(); obj.data.update()
        obj['entranceMiterSide'] = 'x>=y' if keepPositive else 'y>=x'
    for name in ['SW vertical panel rib', 'SE vertical panel rib.099']:
        bpy.data.objects.remove(scene.objects[name], do_unlink=True)
    # One continuous L profile, clear of both wall skins, replaces crossed trim.
    obj = scene.objects['Corner flashing']
    profile = [(-.10, -.10), (.32, -.10), (.32, -.05), (-.05, -.05), (-.05, .32), (-.10, .32)]
    vertices = [(x * feet, y * feet, z * feet) for z in [0, 24] for x, y in profile]
    faces = [tuple(range(5, -1, -1)), tuple(range(6, 12))]
    faces += [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)]
    material = obj.data.materials[0]
    mesh = bpy.data.meshes.new('entranceCornerFlashing'); mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material); mesh.update(); obj.data = mesh
    obj.matrix_world.identity()
    scene['entranceCornerMitered'] = True
report = {}
for name, side in [('SW wall', 1), ('SE wall.209', -1)]:
    obj = scene.objects[name]
    values = [side * ((obj.matrix_world @ v.co).x - (obj.matrix_world @ v.co).y) for v in obj.data.vertices]
    assert min(values) >= -.00001, f'{name} crosses the miter'
    report[name] = {'vertices': len(values), 'minimumJointClearance': min(values)}
assert 'SW vertical panel rib' not in scene.objects and 'SE vertical panel rib.099' not in scene.objects
(root / 'output/entranceCornerValidation.json').write_text(json.dumps(report, indent=2))
print('Entrance corner fixed: mitered wall joint, two crossed ribs removed, continuous L flashing.')
