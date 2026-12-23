from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdfium
import math
BASE=Path('Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial')
d=BASE/'Figuras/Metodologia';d.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
W,H=500,570;c=canvas.Canvas(str(d/'flujo_metodologico.pdf'),pagesize=(W,H));c.setTitle('Metodología CNN-JSCC con pérdidas espaciales de paquetes')
navy='#17364A';line='#AABBC4';amber='#936D35';gray='#657985'
def center(t,x,top,w,size=14,bold=False):
 c.setFont('ArialBold' if bold else 'Arial',size);c.setFillColor(HexColor(navy));c.drawCentredString(x+w/2,H-top-size*.85,t)
def box(x,top,w,h,title,lines,pending=False):
 c.setStrokeColor(HexColor(amber if pending else line));c.setFillColor(HexColor('#FFFDF8' if pending else '#F1F6F7'));c.setLineWidth(1)
 c.setDash(4,3) if pending else c.setDash();c.roundRect(x,H-top-h,w,h,5,fill=1,stroke=1);c.setDash()
 center(title,x,top+10,w,16,True)
 for j,t in enumerate(lines):center(t,x,top+34+j*18,w,14)
def arrow(x1,y1,x2,y2,dashed=False):
 c.setStrokeColor(HexColor(gray));c.setFillColor(HexColor(gray));c.setLineWidth(1.2);c.setDash(4,3) if dashed else c.setDash();c.line(x1,H-y1,x2,H-y2);c.setDash()
 ang=math.atan2(-(y2-y1),x2-x1);end=(x2,H-y2);p=c.beginPath();p.moveTo(*end)
 for a in (ang+2.65,ang-2.65):p.lineTo(end[0]+6*math.cos(a),end[1]+6*math.sin(a))
 p.close();c.drawPath(p,fill=1,stroke=0)
center('Metodología de transmisión y evaluación',10,14,480,21,True)
box(35,58,430,61,'Datos RGB: piloto COCO 2017',['Entrenamiento / validación / prueba reservada'])
arrow(250,119,250,140)
box(35,140,430,79,'Entrenamiento conjunto y selección',['Sin pérdidas y después con borrados aleatorios','Selección por MSE de validación; pesos registrados'])
arrow(250,219,250,240)
box(35,240,430,80,'Transmisión y reconstrucción CNN-JSCC',['Parches → latentes → paquetes → canal PEC','Recepción por ID y máscara → decodificador RGB'])
box(25,353,220,79,'Escenarios previstos',['Objeto / fondo / general','Igual carga útil perdida'],True)
box(265,353,210,79,'Evaluación prevista',['PSNR / SSIM por imagen','Faster R-CNN: mAP / Recall'],True)
arrow(135,353,135,320,True);arrow(370,320,370,353,True)
arrow(370,432,370,451,True)
box(35,451,430,79,'Análisis estadístico previsto',['Comparaciones pareadas y bootstrap por imagen','Asociación visual-semántica mediante Spearman'],True)
center('Continuo: piloto disponible  |  Discontinuo: evaluación pendiente',10,548,480,13)
c.save()
r=pdfium.PdfDocument(d/'flujo_metodologico.pdf');r[0].render(scale=2).to_pil().save('tmp/pdfs/metodologia_20261209/flujo_metodologico.png')
