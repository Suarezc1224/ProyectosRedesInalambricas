from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdfium
import math
ROOT=Path('Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial')
OUT=ROOT/'Figuras/Metodologia';TMP=Path('tmp/pdfs/metodologia_20261209');TMP.mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
NAVY='#17364A';BLUE='#267095';TEAL='#4D9085';RED='#BF665B';GREY='#DCE5E9';MUTED='#687D88';AMBER='#A7793D'
class Diagram:
 def __init__(self,name,h):
  self.h=h;self.name=name;self.c=canvas.Canvas(str(OUT/(name+'.pdf')),pagesize=(620,h));self.c.setTitle('Experimental workflow' if 'workflow' in name else 'CNN-JSCC system architecture')
 def text(self,t,x,y,size=15,bold=False,col=NAVY,center=False):
  c=self.c;c.setFont('ArialBold' if bold else 'Arial',size);c.setFillColor(HexColor(col));(c.drawCentredString if center else c.drawString)(x,self.h-y-size*.85,t)
 def rect(self,x,y,w,h,col=GREY,stroke=None,dash=False):
  c=self.c;c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(stroke or col));c.setLineWidth(1.2);c.setDash(4,3) if dash else c.setDash();c.rect(x,self.h-y-h,w,h,fill=1,stroke=bool(stroke));c.setDash()
 def arrow(self,points,dash=False):
  c=self.c;c.setStrokeColor(HexColor(MUTED));c.setFillColor(HexColor(MUTED));c.setLineWidth(1.4);c.setDash(4,3) if dash else c.setDash()
  for (x1,y1),(x2,y2) in zip(points,points[1:]):c.line(x1,self.h-y1,x2,self.h-y2)
  c.setDash();x1,y1=points[-2];x2,y2=points[-1];a=math.atan2(-(y2-y1),x2-x1);p=c.beginPath();p.moveTo(x2,self.h-y2)
  for v in (a+2.65,a-2.65):p.lineTo(x2+6*math.cos(v),self.h-y2+6*math.sin(v))
  p.close();c.drawPath(p,fill=1,stroke=0)
 def grid(self,x,y,w,loss=(),obj=True):
  for r in range(5):
   for k in range(5):
    j=r*5+k;self.rect(x+k*w/5,y+r*w/5,w/5-2,w/5-2,RED if j in loss else TEAL if obj and 1<=r<=3 and 1<=k<=3 else GREY)
 def image(self,x,y,w):
  colors=['#A8C5CE','#B9D4D9','#D2DEDB','#7C9F92','#ADC2B1']
  for r in range(5):
   for k in range(5):self.rect(x+k*w/5,y+r*w/5,w/5-1,w/5-1,colors[(r+k)%5])
 def layers(self,x,y,decoder=False):
  dims=[(18,72),(25,60),(32,47),(40,32)] if not decoder else [(40,32),(32,47),(25,60),(18,72)]
  for j,(w,h) in enumerate(dims):
   for i in range(3):self.rect(x+j*26+i*3,y+(72-h)/2+i*3,w,h,['#C2DAE5','#92BDCE','#5993AE','#267095'][j],stroke='#FFFFFF')
 def packet(self,x,y,lost=False):
  self.rect(x,y,82,15,'#FFFFFF',stroke=RED if lost else BLUE)
  self.rect(x,y,15,15,RED if lost else BLUE)
  for k in range(5):self.rect(x+21+k*11,y+4,7,7,GREY)
  if lost:
   c=self.c;c.setStrokeColor(HexColor(RED));c.line(x,y and self.h-y or self.h,x+82,self.h-y-15)
 def finish(self):
  self.c.save();doc=pdfium.PdfDocument(OUT/(self.name+'.pdf'));doc[0].render(scale=2).to_pil().save(TMP/(self.name+'.png'))
# Study workflow: all visual examples are explicitly schematic.
d=Diagram('experimental_workflow_en',600)
d.text('Experimental workflow',310,12,24,True,center=True)
d.image(35,66,68);d.text('COCO 2017',69,144,15,True,center=True)
d.arrow([(112,99),(147,99)])
for j,(name,count,col) in enumerate([('Train','256',BLUE),('Validation','64',TEAL),('Test','32',MUTED)]):
 x=165+j*145
 for k in range(3):d.rect(x+k*5,67+k*5,44,50,'#FFFFFF',stroke=col)
 d.text(count,x+22,90,17,True,col,True);d.text(name,x+30,139,15,True,col,True)
d.text('Reserved',485,160,13,col=MUTED)
d.arrow([(195,161),(195,195),(240,195),(240,207)]);d.arrow([(375,161),(375,185),(585,185),(585,314),(530,314)])
d.text('Pilot training',30,206,17,True)
for j,(name,n,col) in enumerate([('No loss',10,BLUE),('Random loss',20,TEAL)]):
 x=180+j*195
 for k in range(n):d.rect(x+(k%10)*13,210+(k//10)*15,9,9,col)
 d.text(str(n)+' epochs',x,249,15,True,col);d.text(name,x,271,14)
d.arrow([(322,227),(360,227)]);d.arrow([(310,293),(310,302)])
d.text('Validation selects fixed weights',310,307,15,True,center=True)
d.arrow([(310,329),(310,352)],True)
d.rect(20,352,580,134,'#FFFFFF',stroke=AMBER,dash=True)
d.text('Spatial-loss comparison',36,363,17,True)
for j,(name,loss) in enumerate([('Object',(6,12,18)),('Background',(0,4,24)),('Global',(3,12,20))]):
 x=82+j*190;d.grid(x,394,67,loss);d.text(name,x+33,468,14,True,center=True)
d.text('Same image • same loss count • equal payload',310,503,14,True,center=True)
d.arrow([(310,525),(310,534),(123,534),(123,543)],True);d.arrow([(310,534),(310,543)],True);d.arrow([(310,534),(519,534),(519,543)],True)
for j,label in enumerate(['PSNR / SSIM','mAP / Recall','Paired analysis']):
 x=32+j*198;d.rect(x,544,183,34,'#FFFFFF',stroke=AMBER,dash=True);d.text(label,x+91,554,15,True,center=True)
d.text('Dashed: planned evaluation  |  Grids: schematic loss patterns',310,584,11,col=MUTED,center=True)
d.finish()
# Architecture: topology and representations, with concise labels.
d=Diagram('system_architecture_en',650)
d.text('CNN-JSCC system architecture',310,13,24,True,center=True)
centers=[78,235,392,548]
for x,label in zip(centers,['RGB patches','Patch encoder','Packetizer','Erasure channel']):d.text(label,x,66,15,True,center=True)
d.image(38,108,78);d.layers(181,112)
for j in range(4):d.packet(351,108+j*23)
for j in range(4):d.packet(509,108+j*23,j in (1,3))
for a,b in [(122,169),(307,338),(445,496)]:d.arrow([(a,148),(b,148)])
d.text('16 × 16',78,215,14,center=True);d.text('Conv → latent',235,215,14,center=True);d.text('64 float32',392,215,14,center=True);d.text('Exact drops',548,215,14,center=True)
d.text('256 positions',78,237,12,col=MUTED,center=True);d.text('Conv: 16, 32 • latent: 64',235,237,11,col=MUTED,center=True);d.text('ID • row • column',392,237,12,col=MUTED,center=True);d.text('Seeded sampling',548,237,12,col=MUTED,center=True)
d.arrow([(594,149),(605,149),(605,280),(20,280),(20,397),(31,397)])
for x,label in [(96,'Receiver'),(310,'Spatial decoder'),(525,'RGB output')]:d.text(label,x,315,17,True,center=True)
d.grid(35,360,70,loss=(0,7,18),obj=False);d.text('+',116,378,25,True);
for r in range(5):
 for k in range(5):d.rect(142+k*11,360+r*11,9,9,'#17364A' if r*5+k in (0,7,18) else '#FFFFFF',stroke=GREY)

d.text('Latents',70,443,14,center=True);d.text('Mask',170,443,14,center=True)
d.layers(255,361,True);d.image(487,360,78)
d.arrow([(210,397),(246,397)]);d.arrow([(390,397),(470,397)])
d.text('Missing → zeros',96,471,14,center=True);d.text('65 → 64 → RGB',310,471,14,center=True);d.text('256 × 256',525,471,14,center=True)
d.text('ID-based assembly',96,495,12,col=MUTED,center=True);d.text('Four upsampling stages',310,495,12,col=MUTED,center=True);d.text('Sigmoid',525,495,12,col=MUTED,center=True)
d.arrow([(569,398),(601,398),(601,529),(525,529),(525,544)],True)
d.rect(310,545,285,60,'#FFFFFF',stroke=AMBER,dash=True);d.text('Planned evaluation',452,555,17,True,center=True);d.text('PSNR / SSIM • Faster R-CNN',452,581,14,center=True)
d.text('Original reference',136,567,15,True,center=True);d.arrow([(238,575),(310,575)],True)
d.text('Solid: implemented path  |  Dashed: planned evaluation',310,620,12,col=MUTED,center=True)
d.text('Representation symbols are schematic, not reconstructed images',310,637,10,col=MUTED,center=True)
d.finish()

