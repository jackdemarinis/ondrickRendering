import json,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
p=json.load(open('references/cad/1241-architecture.json'));a=p['OBJECTS'];h={o['handle'][-1]:o for o in a}
regions={'plan':(7909.049156162495,22805.645348069276,2592,900),'sw':(12660.86592682959,21723.36003648124,2592,325.5),'se':(12630.86592682959,21148.85414944837,900,325.5),'ne':(14286.404023566007,21148.85414944837,900,325.5)}
out={}
for name,(x,y,w,ht) in regions.items():
 seg=[]; data=[]
 for o in a:
  if o.get('entmode')!=2:continue
  typ=o.get('entity'); pts=[]
  if typ=='LINE':pts=[o['start'],o['end']]
  if typ=='LWPOLYLINE':pts=o['points']+([o['points'][0]] if o.get('flag',0)&512 and o['points'] else [])
  if len(pts)<2:continue
  if not all(x-100<t[0]<x+w+100 and y-100<t[1]<y+ht+100 for t in pts):continue
  layer=h.get(o['layer'][-1],{}).get('name','')
  if any(z in layer.upper() for z in ['DIM','GRID','BUBBLE']):continue
  pp=[[(t[0]-x)/12,(t[1]-y)/12] for t in pts]
  data.append({'layer':layer,'points_ft':pp,'handle':o['handle'][-1]})
  seg.extend(zip(pp[:-1],pp[1:]))
 out[name]={'origin_inches':[x,y],'width_ft':w/12,'height_ft':ht/12,'paths':data}
 fig,ax=plt.subplots(figsize=(18,7));ax.add_collection(LineCollection(seg,linewidths=.5));ax.set_xlim(-3,w/12+3);ax.set_ylim(-3,ht/12+3);ax.set_aspect('equal');ax.grid(alpha=.15);ax.set_title(name+' • native DWG coordinates in feet');fig.savefig('references/cad/'+name+'-geometry.png',dpi=160);plt.close(fig)
json.dump(out,open('references/cad/architectural-guides-feet.json','w'),indent=2)
print({k:len(v['paths']) for k,v in out.items()})
