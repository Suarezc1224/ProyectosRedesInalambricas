from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
import pypdfium2 as pdfium
import math
BASE=Path('Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial')
d=BASE/'Figuras/Metodologia';d.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
W,H=600,780;c=canvas.Canvas(str(d/'diagrama_bloques_sistema.pdf'),pagesize=(W,H));c.setTitle('Estructura del sistema CNN-JSCC y canal PEC')
navy='#17364A';gray='#657985';amber='#936D35'
def center(t,x,top,w,size=16,bold=False):
 c.setFont('ArialBold' if bold else 'Arial',size);c.setFillColor(HexColor(navy));c.drawCentredString(x+w/2,H-top-size*.85,t)
def box(x,top,w,h,title,lines,pending=False,size=16):
 c.setStrokeColor(HexColor(amber if pending else '#AABBC4'));c.setFillColor(HexColor('#FFFDF8' if pending else '#F1F6F7'));c.setLineWidth(1)
 c.setDash(4,3) if pending else c.setDash();c.roundRect(x,H-top-h,w,h,5,fill=1,stroke=1);c.setDash()
 center(title,x,top+10,w,18,True)
 for j,t in enumerate(lines):center(t,x,top+37+j*20,w,size)
def arrow(x1,y1,x2,y2,dashed=False):
 c.setStrokeColor(HexColor(gray));c.setFillColor(HexColor(gray));c.setLineWidth(1.2);c.setDash(4,3) if dashed else c.setDash();c.line(x1,H-y1,x2,H-y2);c.setDash()
 ang=math.atan2(-(y2-y1),x2-x1);end=(x2,H-y2);p=c.beginPath();p.moveTo(*end)
 for a in (ang+2.65,ang-2.65):p.lineTo(end[0]+6*math.cos(a),end[1]+6*math.sin(a))
 p.close();c.drawPath(p,fill=1,stroke=0)
center('Estructura del sistema CNN-JSCC',10,12,580,24,True)
box(45,53,510,80,'Entrada y preprocesamiento',['Imagen RGB de 256 × 256 píxeles; valores entre 0 y 1','256 parches independientes de 16 × 16 píxeles'])
arrow(300,133,300,145)
box(45,145,510,111,'Codificador compartido por parche',['Conv2D: 3 → 16 canales, después 16 → 32; ReLU','Aplanamiento y proyección a 64 valores latentes','Normalización por paquete; origen espacial conservado'])
arrow(175,256,175,276)
box(45,276,245,92,'Paquetización',['ID + fila + columna','64 float32; 256 bytes de carga'],size=14)
box(325,276,230,92,'Canal PEC',['Descartes exactos','Sin reemplazo; semilla registrada'],size=14)
arrow(290,322,325,322);arrow(440,368,440,390)
box(45,390,510,92,'Recepción y ensamblado espacial',['Ubicación por ID; latentes ausentes completados con ceros','Cuadrícula de 64 canales y máscara binaria adicional'])
arrow(300,482,300,502)
box(45,502,510,112,'Decodificador convolucional',['Concatenación: 65 canales; Conv2D y ReLU','Cuatro etapas ConvTranspose2D: 32, 16, 16 y 3 canales','Sobremuestreo hasta 256 × 256; salida Sigmoid'])
arrow(300,614,300,634)
box(45,634,510,61,'Imagen reconstruida',['Salida RGB; referencia sin pérdidas con los mismos pesos'])
arrow(300,695,300,713,True)
box(45,713,510,47,'Evaluación posterior prevista',[],True)
center('PSNR / SSIM y Faster R-CNN para mAP / Recall',45,740,510,14)
# Direct original-image reference remains outside the receiver.
arrow(555,89,579,89,True);arrow(579,89,579,736,True);arrow(579,736,555,736,True)
c.save()
assert len(PdfReader(d/'diagrama_bloques_sistema.pdf').pages)==1
out=Path('tmp/pdfs/metodologia_20261209');out.mkdir(parents=True,exist_ok=True)
r=pdfium.PdfDocument(d/'diagrama_bloques_sistema.pdf');r[0].render(scale=1.5).to_pil().save(out/'diagrama_bloques_sistema.png')

