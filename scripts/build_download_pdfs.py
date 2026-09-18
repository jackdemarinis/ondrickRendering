"""Create three clean, print-friendly PDF stills and copy client downloads."""
from pathlib import Path
import shutil
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.colors import HexColor
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'output/pdf';OUTPUT.mkdir(parents=True,exist_ok=True)
DOWNLOADS=ROOT/'website/public/downloads';DOWNLOADS.mkdir(parents=True,exist_ok=True)
views=[('hero','ondrick-storefront','Storefront & service elevation'),('service','ondrick-service-facade','Service facade'),('site','ondrick-building-site','Building & site')]
W,H=landscape(A3);margin=36
for index,(source,filename,title) in enumerate(views,1):
    target=OUTPUT/(filename+'.pdf');c=canvas.Canvas(str(target),pagesize=(W,H),pageCompression=1)
    c.setTitle('672 Fuller Road - '+title);c.setAuthor('Sage Engineering & Contracting, Inc.');c.setSubject('Proposed Ondrick building - architectural visualization')
    c.setFillColor(HexColor('#ffffff'));c.rect(0,0,W,H,fill=1,stroke=0)
    c.saveState();p=c.beginPath();p.rect(margin,H-80,111,46);c.clipPath(p,stroke=0,fill=0)
    c.drawImage(str(ROOT/'website/public/media/sage-logo.jpg'),margin,H-84,width=376,height=50,mask='auto');c.restoreState()
    c.setFillColor(HexColor('#29352b'));c.setFont('Helvetica',25);c.drawString(178,H-51,'672 Fuller Road')
    c.setFillColor(HexColor('#687363'));c.setFont('Helvetica',11);c.drawString(178,H-71,'Ondrick | Chicopee, Massachusetts')
    c.setFont('Helvetica-Bold',10);c.drawRightString(W-margin,H-49,f'VIEW {index:02d} / 03')
    c.setStrokeColor(HexColor('#d5ddcf'));c.line(margin,H-98,W-margin,H-98)
    image=Image.open(ROOT/'output'/f'client-{source}.png');iw,ih=image.size
    areaW=W-2*margin;areaH=H-206;scale=min(areaW/iw,areaH/ih);drawW,drawH=iw*scale,ih*scale
    x=(W-drawW)/2;y=94+(areaH-drawH)/2
    c.drawImage(str(ROOT/'output'/f'client-{source}.png'),x,y,width=drawW,height=drawH,mask='auto')
    c.setFillColor(HexColor('#29352b'));c.setFont('Helvetica',17);c.drawString(margin,67,title)
    c.setFillColor(HexColor('#687363'));c.setFont('Helvetica',10);c.drawRightString(W-margin,69,'PROPOSED EXTERIOR')
    c.setStrokeColor(HexColor('#d5ddcf'));c.line(margin,49,W-margin,49)
    c.setFont('Helvetica',9);c.drawString(margin,29,'Architectural visualization. Finishes, planting and site layout are illustrative.')
    c.drawRightString(W-margin,29,'SAGE Engineering & Contracting, Inc.')
    c.showPage();c.save();shutil.copy2(target,DOWNLOADS/target.name)
    print(target)
shutil.copy2(ROOT/'output/ondrick-672-fuller.blend',DOWNLOADS/'ondrick-672-fuller.blend')
print('Copied the updated Blender scene. No SketchUp source is included.')
