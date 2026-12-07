"""Print-friendly family craft checklist, built from authoritative story JSON."""
import json, math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import letter
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf/liza-craft-checklist.pdf'
W,H=letter
INK=HexColor('#23313d'); PURPLE=HexColor('#684e91'); LINE=HexColor('#c9c8cd'); LIGHT=HexColor('#f5f4f8')
c=canvas.Canvas(str(OUT),pagesize=letter)
c.setTitle("Liza's Heartlight Quest - Family Craft Checklist")
c.setAuthor('Heartlight Quest')

def text(x,y,s,size=11,bold=False,color=INK):
 c.setFillColor(color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,s)
def wrap(x,y,s,width,size=10,leading=14):
 for line in simpleSplit(s,'Helvetica',size,width):text(x,y,line,size);y-=leading
 return y

def box(x,y,label,size=10):
 c.setStrokeColor(INK);c.setLineWidth(.8);c.rect(x,y-1,9,9,fill=0,stroke=1);text(x+15,y,label,size)
def poly(points,fill,stroke=INK,lw=1):
 p=c.beginPath();p.moveTo(*points[0])
 for xy in points[1:]:p.lineTo(*xy)
 p.close();c.setFillColor(fill);c.setStrokeColor(stroke);c.setLineWidth(lw);c.drawPath(p,fill=1,stroke=1)
def ellipse(x,y,rx,ry,fill,stroke=INK):
 c.setFillColor(fill);c.setStrokeColor(stroke);c.setLineWidth(1);c.ellipse(x-rx,y-ry,x+rx,y+ry,fill=1,stroke=1)
def crystal(cx,cy):
 c.saveState();c.translate(cx,cy)
 ellipse(0,-44,58,11,HexColor('#e9eef2'),HexColor('#8da1b3'))
 def shard(x,y,h,w):
  pts=[(x-w,y),(x-w,y+h*.70),(x,y+h),(x+w,y+h*.70),(x+w,y),(x,y-7)]
  poly(pts,HexColor('#bde6fa'),HexColor('#4f779e'))
  poly([(x,y-7),(x,y+h),(x+w,y+h*.7),(x+w,y)],HexColor('#a8a4e8'),HexColor('#4f779e'))
  c.setStrokeColor(white);c.line(x-w*.6,y+8,x-w*.6,y+h*.65)
 shard(-34,-38,53,13);shard(0,-40,100,22);shard(37,-36,62,14)
 for x,y in [(-47,35),(43,56)]:
  c.setStrokeColor(PURPLE);c.line(x-5,y,x+5,y);c.line(x,y-5,x,y+5)
 c.restoreState()
def tree(cx,cy):
 c.saveState();c.translate(cx,cy);c.scale(.80,.80)
 poly([(-20,-48),(-8,3),(-17,42),(0,31),(15,44),(10,0),(22,-48)],HexColor('#c5905d'),HexColor('#6e543d'))
 poly([(-38,-49),(-12,-34),(12,-35),(38,-49)],HexColor('#c5905d'),HexColor('#6e543d'))
 for x,y,r in [(-38,25,25),(-22,49,27),(10,54,31),(37,31,28),(3,22,33)]:ellipse(x,y,r,r*.83,HexColor('#b7d8a1'),HexColor('#5c8051'))
 c.setStrokeColor(HexColor('#6e543d'));c.setLineWidth(2);c.line(-5,-26,-3,-43);c.line(5,-22,8,-40)
 ellipse(-6,-6,2.2,3,INK);ellipse(7,-6,2.2,3,INK)
 p=c.beginPath();p.moveTo(-5,-16);p.curveTo(-1,-21,4,-21,9,-15);c.drawPath(p)
 for x in [-40,37]:
  c.setStrokeColor(HexColor('#a1814a'));c.line(x,10,x,-9);ellipse(x,-14,7,9,HexColor('#e0d3fa'),PURPLE)
 c.restoreState()
def chest(cx,cy):
 c.saveState();c.translate(cx,cy)
 poly([(-55,-44),(44,-44),(56,-28),(56,14),(-55,14)],HexColor('#c78d57'),HexColor('#6e543d'))
 poly([(44,-44),(56,-28),(56,14),(44,0)],HexColor('#a97042'),HexColor('#6e543d'))
 poly([(-55,14),(-55,33),(-39,51),(36,51),(54,33),(54,14)],HexColor('#e1b273'),HexColor('#6e543d'))
 for x in [-37,29]:poly([(x,-44),(x+10,-44),(x+10,51),(x,51)],HexColor('#f0d283'),HexColor('#987945'))
 c.setStrokeColor(HexColor('#6e543d'));c.line(-55,14,54,14)
 poly([(-8,-10),(11,-10),(11,16),(-8,16)],HexColor('#f0d283'),HexColor('#987945'))
 ellipse(1,5,3.2,4,INK);poly([(-1,3),(3,3),(5,-4),(-3,-4)],INK)
 for x in [-47,45]:ellipse(x,-35,2,2,HexColor('#f0d283'),HexColor('#987945'))
 c.restoreState()

def header(kicker,title,sub,page):
 text(36,752,kicker.upper(),10,True,PURPLE);text(36,723,title,24,True)
 wrap(36,702,sub,540,11,15)
 c.setStrokeColor(LINE);c.line(36,678,576,678)
 text(36,22,"Liza's Heartlight Quest  |  Print on US Letter at 100% / Actual Size",8,color=HexColor('#667078'))
 text(552,22,str(page)+'/2',8,color=HexColor('#667078'))

header('For Grandma & Liza','Make our three magical landmarks',
       'Three crafts. Three sensors. Reuse them in the tutorial and every story chapter.',1)
text(36,650,'Gather supplies',12,True)
for x,y,label in [(36,628,'Cardboard / boxes'),(220,628,'Colored paper / foil'),(410,628,'Crayons / markers'),(36,608,'Glue / tape'),(220,608,'Scissors'),(410,608,'Optional: ribbon / gems')]:box(x,y,label,10)
projects=[('Moon Crystal','1',crystal,'Fold or roll cardboard into crystal shapes. Decorate with blue and purple paper or foil.'),('Elder Tree','2',tree,'Build a cardboard trunk and branches. Add green paper leaves and a friendly face.'),('Treasure Chest','3',chest,'Decorate a shoebox with gold paper strips. Add a pretend lock and paper jewels.')]
for i,(name,num,draw,idea) in enumerate(projects):
 top=579-i*148
 c.setStrokeColor(LINE);c.setFillColor(white);c.roundRect(36,top-138,540,138,8,fill=1,stroke=1)
 draw(115,top-70)
 text(196,top-25,'SENSOR '+num,9,True,PURPLE);text(196,top-47,name,18,True)
 wrap(196,top-66,idea,354,10,13)
 box(196,top-107,'Craft made');box(337,top-107,'Sensor placed')
 text(196,top-126,'Room: ______________________________________',10)
text(36,118,'Set up the magic',12,True)
wrap(36,99,'Put each landmark in a different room. A grown-up installs each sensor. Leave its receiving window uncovered and facing outward so the wand can reach it.',540,10,14)
text(36,51,'Start with these three. Everything on page 2 is optional!',11,True,PURPLE)
c.showPage()
header('Optional extras','Little treasures to make together',
       'Paper tokens, drawings, or simple crafts all count. No extra sensors needed.',2)
# Extract all collect-mode treasures in story order; names stay exact.
p=ROOT/'hub/adventures';cfg=json.loads((p/'campaign.json').read_text());rows=[]
for file in [cfg['tutorial']]+cfg['chapters']:
 d=json.loads((p/file).read_text());hunts=[s for s in d['steps'] if s.get('mode')=='collect']
 stage='Great Wolf Lodge tutorial' if d.get('training') else d['title'].removeprefix('The ')
 for i,h in enumerate(hunts):
  label=stage+(' - hunt '+str(i+1) if len(hunts)>1 else '')
  rows.append((label,[h['items_by_station'][str(k)] for k in [1,2,3]]))
xs=[36,216,396];colw=180
for x,num,name in zip(xs,[1,2,3],['Moon Crystal','Elder Tree','Treasure Chest']):
 text(x+8,651,'#'+str(num)+'  '+name,11,True,PURPLE)
text(36,629,'Make each item below, then place it beside its matching landmark.',10)
y=610
for title,items in rows:
 c.setFillColor(LIGHT);c.rect(36,y-21,540,21,fill=1,stroke=0)
 text(44,y-15,title,11,True)
 for x,item in zip(xs,items):box(x+8,y-43,item,10)
 c.setStrokeColor(LINE);c.setLineWidth(.5);c.line(36,y-58,576,y-58)
 y-=66
text(36,65,'Make it your own',11,True,PURPLE)
wrap(36,48,'Paper stars work for sparks and marks. Foil balls make pearls. A leaf, ribbon, or drawn token can stand in for any treasure.',540,9,12)
c.save()
print(OUT)
