"""Cardstock standees: illustrated fronts + integrated triangular fold-back easels."""
import ast,json,math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor,white
from reportlab.lib.utils import simpleSplit
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf/liza-cardstock-cutouts.pdf'
c=canvas.Canvas(str(OUT),pagesize=letter)
c.setTitle("Liza's Heartlight Quest - Fold-back Cardstock Standees")
c.setAuthor('Heartlight Quest')
INK=HexColor('#23313d');PURPLE=HexColor('#684e91');LINE=HexColor('#c9c8cd');LIGHT=HexColor('#f5f4f8')
# Reuse the three vector illustrations from the checklist, without executing its PDF build.
source=(ROOT/'cards/build_craft_checklist.py').read_text()
for node in ast.parse(source).body:
 if isinstance(node,ast.FunctionDef) and node.name in ['text','wrap','poly','ellipse','crystal','tree','chest']:
  exec(compile(ast.Module(body=[node],type_ignores=[]),str(ROOT/'cards/build_craft_checklist.py'),'exec'),globals())
BLUE=HexColor('#b8dff4');GOLD=HexColor('#eac76c');GREEN=HexColor('#b3d69a');LILAC=HexColor('#ceb9ed');PINK=HexColor('#efbdcf')
NAMES=['Moon Crystal','Elder Tree','Treasure Chest']
manifest=[]

def center(x,y,s,size=10,bold=False,color=INK):
 c.setFillColor(color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawCentredString(x,y,s)
def line(a,b,color=INK,lw=1,dash=None):
 c.setStrokeColor(color);c.setLineWidth(lw);c.setDash(dash or []);c.line(*a,*b);c.setDash([])
def path(points,fill=white,stroke=INK,lw=1):poly(points,fill,stroke,lw)
def heading(title,subtitle,page):
 text(36,754,"LIZA'S HEARTLIGHT QUEST",9,True,PURPLE);text(36,730,title,21,True)
 wrap(36,712,subtitle,540,10,13)
 text(36,22,'US Letter | SINGLE-SIDED | Actual Size / 100% | Solid = cut; dashed = fold',8,color=HexColor('#667078'))
 text(553,22,str(page)+'/8',8,color=HexColor('#667078'))

def star(x,y,r=30,fill=GOLD):
 pts=[]
 for i in range(10):
  a=math.pi/2+i*math.pi/5;rr=r if i%2==0 else r*.43;pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 path(pts,fill)
def leaf(x,y,fill=GREEN):
 p=c.beginPath();p.moveTo(x-28,y-21);p.curveTo(x-41,y+16,x-6,y+40,x+29,y+26);p.curveTo(x+38,y-2,x+7,y-30,x-28,y-21);c.setFillColor(fill);c.setStrokeColor(INK);c.drawPath(p,fill=1,stroke=1);line((x-26,y-20),(x+23,y+23),HexColor('#597549'))
def gem(x,y,fill=BLUE):
 path([(x-26,y),(x-20,y+24),(x,y+38),(x+23,y+22),(x+27,y-9),(x+2,y-34),(x-24,y-18)],fill)
 line((x,y+38),(x+2,y-34),PURPLE);line((x-26,y),(x+23,y+22),PURPLE)
def drop(x,y):
 p=c.beginPath();p.moveTo(x,y+40);p.curveTo(x-6,y+20,x-34,y-2,x-27,y-21);p.curveTo(x-16,y-48,x+25,y-45,x+29,y-20);p.curveTo(x+34,y-1,x+9,y+22,x,y+40);c.setFillColor(BLUE);c.setStrokeColor(INK);c.drawPath(p,fill=1,stroke=1);line((x-16,y-11),(x-13,y+3),white,3)
def bell(x,y,fill=GOLD):
 p=c.beginPath();p.moveTo(x-28,y-12);p.lineTo(x-19,y+1);p.curveTo(x-19,y+31,x+18,y+31,x+19,y+1);p.lineTo(x+28,y-12);p.close();c.setFillColor(fill);c.setStrokeColor(INK);c.drawPath(p,fill=1,stroke=1);ellipse(x,y-16,7,6,GOLD);ellipse(x,y+31,6,7,white);line((x-28,y-12),(x+28,y-12))
def ribbon(x,y,fill=BLUE):
 path([(x-31,y+25),(x-14,y+31),(x+25,y-25),(x+14,y-21),(x+9,y-36),(x-31,y+25)],fill)
 path([(x+30,y+27),(x+13,y+31),(x-26,y-25),(x-13,y-21),(x-8,y-36),(x+30,y+27)],fill)
 ellipse(x,y+9,8,8,LILAC)
def fern(x,y,fill=GREEN):
 line((x,y-36),(x,y+38),HexColor('#5b8050'),3)
 for j in range(5):
  z=y-19+j*11;w=27-j*3
  path([(x,z),(x-w,z+11),(x-w+6,z+17),(x,z+5)],fill)
  path([(x,z),(x+w,z+11),(x+w-6,z+17),(x,z+5)],fill)
def flower(x,y,fill=PINK):
 for j in range(5):
  a=j*math.tau/5;ellipse(x+math.cos(a)*19,y+math.sin(a)*19,14,16,fill)
 ellipse(x,y,11,11,GOLD)
def key(x,y):
 ellipse(x-12,y+17,19,19,GOLD);ellipse(x-12,y+17,8,8,white)
 path([(x-5,y+4),(x+4,y+9),(x+27,y-24),(x+20,y-29),(x+15,y-22),(x+10,y-26),(x+4,y-18),(x+8,y-13)],GOLD)
def footprint(x,y):
 ellipse(x,y-9,14,26,HexColor('#b0abb4'))
 for a,b,r in [(-15,22,6),(-6,32,7),(6,34,7),(17,26,6)]:ellipse(x+a,y+b,r,r+1,HexColor('#b0abb4'))
def thread(x,y,fill=BLUE):
 path([(x-25,y-28),(x+25,y-28),(x+21,y-17),(x+21,y+17),(x+26,y+29),(x-26,y+29),(x-21,y+17),(x-21,y-17)],HexColor('#d6ad7c'))
 path([(x-21,y-17),(x+21,y-17),(x+21,y+17),(x-21,y+17)],fill)
 for j in range(5):line((x-21,y-13+j*6),(x+21,y-8+j*6),HexColor('#6b8aaf'))
 c.setStrokeColor(fill);c.setLineWidth(3);p=c.beginPath();p.moveTo(x+18,y-4);p.curveTo(x+43,y-18,x+25,y-39,x+42,y-35);c.drawPath(p)
def spoon(x,y):
 ellipse(x-9,y+21,15,21,HexColor('#d4dae1'));path([(x-12,y+1),(x-4,y-2),(x+4,y-15),(x+24,y-22),(x+19,y-32),(x-5,y-22)],HexColor('#d4dae1'))
def glass(x,y):
 ellipse(x-5,y+10,26,27,GOLD);ellipse(x-5,y+10,20,21,BLUE)
 path([(x+9,y-12),(x+17,y-8),(x+33,y-32),(x+25,y-38)],HexColor('#b38b6a'))
 line((x-15,y+17),(x-4,y+27),white,3)
def chime(x,y):
 line((x-30,y+30),(x+30,y+30),GOLD,4);line((x,y+30),(x,y+42))
 for dx,dy in [(-22,-16),(0,-27),(22,-10)]:
  line((x+dx,y+28),(x+dx,y+11));path([(x+dx-5,y+11),(x+dx+5,y+11),(x+dx+5,y+dy),(x+dx-5,y+dy)],BLUE)
def pearl(x,y):
 ellipse(x,y,29,29,HexColor('#edf3f9'),HexColor('#91a5ba'));ellipse(x-9,y+10,8,10,white,white)
 for dx,dy in [(23,28),(-29,-19)]:line((x+dx-4,y+dy),(x+dx+4,y+dy),PURPLE);line((x+dx,y+dy-4),(x+dx,y+dy+4),PURPLE)
def seed(x,y):
 ellipse(x,y-3,15,24,GOLD)
 line((x+14,y+12),(x+27,y+22),PURPLE,2);line((x+19,y+1),(x+36,y+1),PURPLE,2);line((x+16,y-13),(x+29,y-22),PURPLE,2)
def musicbox(x,y):
 path([(x-29,y-24),(x+26,y-24),(x+26,y+5),(x-29,y+5)],LILAC)
 path([(x-29,y+5),(x-24,y+30),(x+31,y+30),(x+26,y+5)],PINK)
 ellipse(x+2,y-9,5,5,GOLD)
 line((x+16,y+35),(x+16,y+51),PURPLE,2);ellipse(x+11,y+35,5,3,PURPLE)

def optional_art(name,x,y):
 if name in ['Moon Spark','Treasure Spark']:star(x,y,32,BLUE if name=='Moon Spark' else GOLD)
 elif name in ['Leaf Spark','Silverleaf','Listening Leaf']:leaf(x,y,HexColor('#d8e5eb') if name=='Silverleaf' else GREEN)
 elif name=='Moon Dewdrop':drop(x,y)
 elif name=='Sunbell':bell(x,y)
 elif name=='Sooty Footprint':footprint(x,y)
 elif name=='Blue Thread':thread(x,y)
 elif name=='Bent Spoon':spoon(x,y)
 elif name=='Prism Chip':gem(x,y,LILAC)
 elif name=='Looking Glass':glass(x,y)
 elif name=='Snow Pearl':pearl(x,y)
 elif name=='Frost Fern':fern(x,y,BLUE)
 elif name=='Winter Chime':chime(x,y)
 elif name=='Rainbow Thread':
  thread(x,y,LILAC)
  for j,col in enumerate([PINK,GOLD,GREEN,BLUE]):line((x-18,y-12+j*8),(x+18,y-8+j*8),col,3)
 elif name=='Root Key':key(x,y)
 elif name=='Wind Ribbon':ribbon(x,y)
 elif name=='Star Petal':flower(x,y,LILAC)
 elif name=='Humming Seed':seed(x,y)
 elif name=='Tiny Music Box':musicbox(x,y)
 elif name=='Pool Mark':
  ellipse(x,y,38,38,HexColor('#edf7fc'));drop(x,y)
 elif name=='Forest Mark':
  ellipse(x,y,38,38,HexColor('#f0f7e9'));leaf(x,y)
 elif name=='Cave Mark':
  ellipse(x,y,38,38,HexColor('#f0ebfa'));gem(x,y)
 else:raise ValueError(name)

# Each net forms a right triangle: upright front, horizontal base, diagonal brace.
# Brace glues at attach height. These lengths are generated, never eyeballed.
def standee(cx,b,w,h,name,sensor,kind='token',stage=''):
 attach=h*.60;depth=h*.23;brace=math.hypot(attach,depth);tab=min(h*.15,32)
 strip=w*.27;left=cx-w/2;right=cx+w/2
 A=b;B=b-depth;C=B-brace;D=C-tab
 # Friendly rounded shield outline provides a white cutting margin, no fiddly tiny cuts.
 shoulder=b+h*.88
 points=[(left,b),(left,shoulder),(cx-w*.38,b+h),(cx+w*.38,b+h),(right,shoulder),(right,b),(cx+strip/2,b),(cx+strip/2,D),(cx-strip/2,D),(cx-strip/2,b)]
 path(points,white,INK,1.1)
 # Shade only the narrow folding support, leaving pictures and edges easy to read.
 c.setFillColor(LIGHT);c.rect(cx-strip/2+.6,D+.6,strip-1.2,b-D-1.2,fill=1,stroke=0)
 for yy,label in [(A,'A'),(B,'B'),(C,'C')]:
  line((cx-strip/2,yy),(cx+strip/2,yy),PURPLE,.9,[4,3])
  text(cx+strip/2+4,yy-2,label,8,True,PURPLE)
 c.saveState();c.translate(cx,(B+C)/2);c.rotate(90);center(0,-2,'REAR BRACE',7 if h<200 else 9,True,PURPLE);c.restoreState()
 center(cx,(A+B)/2-2,'BASE',6.5 if h<200 else 9,True,PURPLE)
 center(cx,(C+D)/2-2,'TAPE TAB',5.7 if h<200 else 8,True,PURPLE)
 if kind=='crystal':
  c.saveState();c.translate(cx,b+h*.53);c.scale(2.1,2.1);crystal(0,0);c.restoreState()
 elif kind=='tree':
  c.saveState();c.translate(cx,b+h*.47);c.scale(2.15,2.15);tree(0,0);c.restoreState()
 elif kind=='chest':
  c.saveState();c.translate(cx,b+h*.53);c.scale(2.1,2.1);chest(0,0);c.restoreState()
 else:
  c.saveState();c.translate(cx,b+h*.58);c.scale(.85,.85);optional_art(name,0,0);c.restoreState()
 lines=simpleSplit(name,'Helvetica-Bold',16 if h>200 else 10,w-14)
 for j,s in enumerate(lines):center(cx,b+23+(len(lines)-1-j)*(19 if h>200 else 12),s,16 if h>200 else 10,True)
 center(cx,b+9,('SENSOR ' if h>200 else '#')+str(sensor)+' - '+NAMES[sensor-1] if h<200 else 'SENSOR '+str(sensor),7 if h<200 else 10,False,PURPLE)
 manifest.append({'name':name,'sensor':sensor,'stage':stage,'front_height_pt':h,'base_depth_pt':depth,'attachment_height_pt':attach,'brace_length_pt':brace,'tab_height_pt':tab,'lowest_y':D,'highest_y':b+h})
 return attach

heading('Cardstock cutouts that stand up','27 standees: 3 large landmarks + 24 little treasures. Keep this page for assembly.',1)
text(36,669,'Print at the office',14,True,PURPLE)
for y,s in [(646,'Use US Letter cardstock, single-sided, at Actual Size / 100%.'),(628,'Turn OFF duplex, booklet mode and multiple-pages-per-sheet.'),(610,'Print pages 2-4 for the three landmarks; pages 5-8 for optional treasures.')]:text(42,y,s,10)
text(36,578,'Cut, score, fold, tape',14,True,PURPLE)
steps=[('1. Cut solid outside lines.','Keep the long support strip attached to the picture. Do not cut dashed lines.'),('2. Score dashed A, B and C.','Use a ruler and an empty ballpoint pen. Fold all three creases toward the blank back.'),('3. Make a triangle behind the picture.','A is the bottom edge of the picture. The short BASE rests on the table; the long REAR BRACE rises behind it.'),('4. Tape tab C to the blank back.','Hold the picture upright. Bring the brace up, flatten the tab against the back, and tape it in place. The tab crease meets the back at the height shown on each page.')]
y=550
for title,detail in steps:
 text(42,y,title,11,True);y=wrap(42,y-17,detail,510,10,14)-18
text(36,300,'Side view after assembly',14,True,PURPLE)
# Side diagram: front=left, foot=right, glue point high on back.
line((126,117),(126,262),INK,4);line((126,117),(212,117),PURPLE,3);line((212,117),(126,222),PURPLE,3);line((126,222),(126,242),HexColor('#bd8d3d'),6)
text(45,270,'PICTURE FRONT',9,True);text(225,175,'Rear brace',10);text(148,96,'Base on table',9);text(143,240,'Tape tab to blank back',9)
line((305,117),(377,117),INK,1.3);line((305,111),(305,123));line((377,111),(377,123));text(305,98,'1-inch print check',9);text(305,82,'Measure before cutting.',9)
wrap(36,63,'These paper stands hold pictures, not electronics. Mount sensors separately and keep receiving windows clear. A grown-up helps with scoring and scissors.',540,9,12)
c.showPage()
for i,(name,kind) in enumerate(zip(NAMES,['crystal','tree','chest'])):
 heading(name+' - large landmark','Cut the solid outside edge, including the attached strip. Dashed A / B / C are folds.',i+2)
 standee(306,365,330,290,name,i+1,kind)
 text(36,66,'Tape-tab target: crease C meets the blank back 2.42 inches above fold A.',10,True,PURPLE)
 text(36,49,'Stand upright, shape the triangle, then tape tab C flat against the back.',10)
 c.showPage()
# Stage rows stay together, three treasures per hunt. Two hunts per sheet.
p=ROOT/'hub/adventures';cfg=json.loads((p/'campaign.json').read_text());groups=[]
for f in [cfg['tutorial']]+cfg['chapters']:
 d=json.loads((p/f).read_text());hunts=[s for s in d['steps'] if s.get('mode')=='collect'];stage='Great Wolf Lodge tutorial' if d.get('training') else d['title'].removeprefix('The ')
 for j,hunt in enumerate(hunts):groups.append((stage+(' - hunt '+str(j+1) if len(hunts)>1 else ''),hunt['items_by_station']))
for sheet in range(4):
 heading('Optional treasures - sheet '+str(sheet+1),'Three across = sensors 1, 2, 3. Keep each support strip attached.',sheet+5)
 for row in range(2):
  stage,items=groups[sheet*2+row];base=552-row*302
  text(36,base+141,stage,12,True,PURPLE)
  for sensor,cx in zip([1,2,3],[126,306,486]):standee(cx,base,146,120,items[str(sensor)],sensor,stage=stage)
 text(36,66,'Small stands: tape-tab crease C meets the blank back 1 inch above fold A.',9,True,PURPLE)
 text(36,49,'Assembly help and a side-view diagram are on page 1.',9)
 c.showPage()
c.save()
(ROOT/'output/pdf/liza-cardstock-cutouts-manifest.json').write_text(json.dumps({'standees':manifest,'pages':8,'units':'points (72 per inch)'},indent=2)+'\n')
assert len(manifest)==27
assert all(x['lowest_y']>78 and x['highest_y']<700 for x in manifest)
print(OUT)
