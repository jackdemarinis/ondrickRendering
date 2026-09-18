import os
os.environ['MPLCONFIGDIR']='/private/tmp/ondrick-mpl'
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
p=json.load(open('references/site/672-fuller-parcel.json'))['features'][0];r=p['geometry']['rings'][0];t=json.load(open('references/site/site-transform.json'));a=t['origin_stateplane_m'];u=t['axis_x_inland'];v=t['axis_y_frontage']
fig,ax=plt.subplots(figsize=(9,9));pts=[((x-a[0])/.3048,(y-a[1])/.3048) for x,y in r];ax.add_patch(Polygon(pts,facecolor='#e6ede5',edgecolor='#153d2d',lw=2));ax.plot(*zip(*pts),'.',c='#153d2d')
# illustrative placement, not an approved civil site plan
b=[]
for x,y in [(35,155),(251,155),(251,230),(35,230)]:b.append((u[0]*x+v[0]*y,u[1]*x+v[1]*y))
ax.add_patch(Polygon(b,facecolor='#bccbd5',edgecolor='#324b62',lw=1.5));ax.text(*[sum(z)/4 for z in zip(*b)],'216′ × 75′\nProposed building\nASSUMED PLACEMENT',ha='center',va='center',fontsize=9)
ax.text(70,-90,'FULLER ROAD',rotation=-35,ha='center',fontsize=12,color='#596575');ax.annotate('N',xy=(-30,300),xytext=(-30,250),arrowprops={'arrowstyle':'->','lw':2},ha='center')
ax.plot([0,100],[-135,-135],c='black',lw=3);ax.text(50,-150,'100 feet',ha='center');ax.set_xlim(-75,490);ax.set_ylim(-225,430);ax.set_aspect('equal');ax.set_xlabel('East (feet from southwest frontage corner)');ax.set_ylabel('North (feet from southwest frontage corner)');ax.grid(alpha=.15)
ax.set_title('672 FULLER ROAD | CHICOPEE\nMassGIS parcel 0181-00004 • FY2026',loc='left',weight='bold');fig.text(.12,.035,'Boundary: MassGIS Massachusetts Property Tax Parcels, accessed 2026-09-17.\nMapped assessor boundary; not a survey. Building placement is illustrative pending civil plan.',fontsize=9);fig.savefig('references/site/672-fuller-massgis-parcel-boundary.png',dpi=200,bbox_inches='tight')
