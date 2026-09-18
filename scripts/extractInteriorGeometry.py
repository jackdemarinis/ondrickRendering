"""Recover native CAD plan geometry, including AutoCAD proxy wall graphics.

Reads the pre-existing LibreDWG JSON conversion. The proxy stream has an
eight-byte header, followed by size/opcode records; opcode 6 is a polyline.
Run from the project root with Python. No screenshot scaling is involved.
"""
import json,struct,collections
p=json.load(open('references/cad/1241-architecture.json'));a=p['OBJECTS'];h={o['handle'][-1]:o for o in a};x,y=7909.049156162495,22805.645348069276
out=[]
for o in a:
 if o.get('entity')!='UNKNOWN_ENT' or o.get('entmode')!=2:continue
 raw=bytes.fromhex(o.get('preview',''));i=8;paths=[]
 while i+8<=len(raw):
  size,kind=struct.unpack_from('<II',raw,i)
  if size<8 or i+size>len(raw):break
  if kind==6:
   n=struct.unpack_from('<I',raw,i+8)[0]
   if 12+24*n<=size and n<10000:
    pts=[struct.unpack_from('<ddd',raw,i+12+j*24) for j in range(n)]
    if all(x-100<t[0]<x+2700 and y-100<t[1]<y+1000 for t in pts):
     paths.append([[(t[0]-x)/12,(t[1]-y)/12] for t in pts])
  i+=size
 if paths:out.append({'handle':o['handle'][-1],'layer':h.get(o['layer'][-1],{}).get('name'),'paths':paths})
result={'source':'1241-ARCH-CURRENT (1).dwg; decoded entity handles retained','originInches':[x,y],'feetToMeters':.3048,'proxyWalls':out,'columns':[],'fixtures':[],'lights':[]}
for o in a:
 if o.get('entmode')!=2:continue
 layer=h.get(o.get('layer',[0])[-1],{}).get('name','')
 if o.get('entity')=='LWPOLYLINE' and layer=='COLUMNS':
  points=[[(v[0]-x)/12,(v[1]-y)/12] for v in o['points']]
  if all(-1<v[0]<217 and -1<v[1]<76 for v in points):result['columns'].append({'handle':o['handle'][-1],'pointsFt':points})
 if o.get('entity')=='INSERT':
  q=[(o['ins_pt'][0]-x)/12,(o['ins_pt'][1]-y)/12]
  if not(0<q[0]<216 and 0<q[1]<75):continue
  entry={'handle':o['handle'][-1],'positionFt':q,'blockHandle':o['block_header'][-1],'rotation':o.get('rotation',0),'scale':o.get('scale',[1,1,1])}
  if layer=='E-LIGHTING':result['lights'].append(entry)
  if layer=='A-ADA Bathroom':result['fixtures'].append(entry)
assert len(result['columns'])==24
assert len(result['lights'])==45
json.dump(result,open('references/cad/interiorGeometry.json','w'),indent=2)
print({key:len(result[key]) for key in ['proxyWalls','columns','fixtures','lights']})
