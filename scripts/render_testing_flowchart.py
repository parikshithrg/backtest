"""Render the developed process as a standalone PNG with Pillow."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math
R=Path(__file__).resolve().parents[1];W,H=1800,2670
im=Image.new('RGB',(W,H),'#f4f7fb');d=ImageDraw.Draw(im)
base=Path('/usr/share/fonts/opentype/urw-base35')
font=lambda n,b=False:ImageFont.truetype(str(base/('NimbusSans-Bold.otf' if b else 'NimbusSans-Regular.otf')),n)
ink='#16314c';blue='#1768a8';green='#23816c';muted='#60748a'
def text_center(x,y,lines,size=31,color=ink,bold=False):
 f=font(size,bold);lines=lines.split('\n');step=size+7
 for i,line in enumerate(lines):
  box=d.textbbox((0,0),line,font=f);d.text((x-(box[2]-box[0])/2,y+i*step),line,font=f,fill=color)
def box(y,lines,kind='normal',x=490,width=820,height=96):
 fill,outline=('#e7f2ff',blue) if kind=='normal' else ('#e6f5ef',green) if kind=='audit' else ('#edf0f3','#8694a2')
 d.rounded_rectangle((x,y,x+width,y+height),radius=18,fill=fill,outline=outline,width=3)
 n=len(lines.split('\n'));text_center(x+width/2,y+(height-n*38)/2-2,lines,31,ink,True)
def arrow(points,color=blue,label=None):
 d.line(points,fill=color,width=4)
 a,b=points[-2:];angle=math.atan2(b[1]-a[1],b[0]-a[0]);l=17
 tri=[b,(b[0]-l*math.cos(angle-.45),b[1]-l*math.sin(angle-.45)),(b[0]-l*math.cos(angle+.45),b[1]-l*math.sin(angle+.45))];d.polygon(tri,fill=color)
 if label:
  x,y=points[0];d.text((x+14,y+7),label,font=font(25,True),fill=color)
text_center(900,44,'BACKTEST RESEARCH PROCESS',52,ink,True)
text_center(900,112,'Reusable backend  |  Audited Reliance pilot  |  Future research shown in grey',27,muted)
ys=[190,320,450,580,710,870,1030,1160,1290,1420,1570,1700,1830,1960,2140,2270,2400]
labels=['Stored prices, corporate actions\nand source evidence','Normalize each stock window once','Freeze inputs, rules and code versions','Register the trial','Input and execution admission passed?','Verified cached result available?','Run isolated stock accounts\nUp to 4 parallel workers','Evaluate every declared cost,\nintrabar and source scenario','Save trades, rejections, cash\nand daily equity; verify and cache','Compact results and metrics','Independent accounting\nand known-answer checks','Chronological prefix replay\nand future-data leakage probes','Robustness: costs, periods,\nconcentration and uncertainty','Final research report\nEdge supported or still unproven?','Freeze a new hypothesis and\nprotected evaluation scope','Unseen shared-capital\nportfolio validation','Prospective observation\nand promotion decision']
for i,(y,label) in enumerate(zip(ys,labels)):
 box(y,label,'audit' if 10<=i<=13 else 'future' if i>=14 else 'normal')
 if i and i not in [5,6]:arrow([(900,ys[i-1]+96),(900,y)],'#8694a2' if i>=14 else green if i>=10 else blue)
arrow([(900,806),(900,870)],label='Yes')
arrow([(490,758),(410,758)],label=None);box(702,'REVIEW / BLOCKED\nRecord reasons\nNo invented returns','future',x=35,width=375,height=126);d.text((425,715),'No',font=font(25,True),fill=muted)
arrow([(900,966),(900,1030)],label='No')
arrow([(1310,918),(1390,918)]);box(865,'Reuse exact\nverified result','normal',x=1390,width=370,height=110);d.text((1325,875),'Yes',font=font(25,True),fill=blue)
arrow([(1575,975),(1575,1468),(1310,1468)])
d.rounded_rectangle((455,1545,1345,2085),radius=25,outline=green,width=2)
text_center(900,2093,'Validation tools completed on the Reliance pilot',25,green)
text_center(900,2542,'Current manifest: 500 stocks  |  Initial imported admission: Reliance 2007–2019',27,muted)
text_center(900,2583,'Per-stock results are isolated accounts. No robust edge was established by the pilot.',27,muted)
im.save(R/'testing-process-flowchart.png')
print(R/'testing-process-flowchart.png')
