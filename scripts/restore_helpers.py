import bpy, math, json, os, ast
from mathutils import Vector
ROOT='/Users/jackdemarinis/Documents/GitHub/Ondrick Rendering';F=.3048;scene=bpy.context.scene
C={n:bpy.data.collections[n] for n in ['Building','Site','Context','Cameras','Lights','References']}
src=open(ROOT+'/scripts/build_building.py').read();tree=ast.parse(src)
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'helpers','exec'))
exec(src[src.index('OH={'):src.index('# Clean walls')])
wall=bpy.data.materials['Satin warm-gray vertical metal | finish assumed'];roof=bpy.data.materials['Standing seam galvanized charcoal'];trim=bpy.data.materials['Charcoal coated steel'];white=bpy.data.materials['Light gray insulated overhead doors'];hardie=bpy.data.materials['Warm light gray Hardie panels'];concrete=bpy.data.materials['Cast concrete'];glass=bpy.data.materials['Low-iron glazing'];interior=bpy.data.materials['Interior shadow']
