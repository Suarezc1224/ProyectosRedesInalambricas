from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdfium
import math
OUT = Path(__file__).resolve().parent
TMP = Path('tmp/pdfs/flujo_20261223')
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
  self.c.save()
  TMP.mkdir(parents=True, exist_ok=True)
  with pdfium.PdfDocument(OUT / (self.name + '.pdf')) as doc:
   doc[0].render(scale=2).to_pil().save(TMP / (self.name + '_preview.png'))

# Example for the planned comparison. Rows and columns refer to the same
# image throughout, not to an inference result or the pilot's real grid size.
PATCH_MAP = ('........', '..moom..', '.moooom.', '.oooooo.', '..m..m..')
CASES = (
    ('No loss', ()),
    ('Object only', ((1, 3), (2, 5), (3, 1))),
    ('Background only', ((0, 2), (1, 7), (4, 3))),
    ('Whole image', ((0, 6), (2, 3), (4, 2))),
)
INK = '#14374C'
ACCENT = '#116D65'
NOTE = '#395669'
PALE = '#DCE6EC'
PAPER = '#FFFFFF'
CROSS = '#BB321C'


def build_workflow():
    for (_, drops), eligible in zip(CASES, ('', 'o', '.', 'o.m')):
        assert len(drops) == len(set(drops)) == (3 if eligible else 0)
        assert all(PATCH_MAP[r][k] in eligible for r, k in drops)

    d = Diagram('experimental_workflow_en', 700)
    c = d.c
    c.setTitle('From pilot training to a controlled comparison of spatial packet loss')
    c.setSubject('Schematic comparison of three packet erasure patterns and a loss-free reference')

    def line(x, y, x2, y2, colour=NOTE, lw=1.5):
        c.setStrokeColor(HexColor(colour))
        c.setLineWidth(lw)
        c.line(x, d.h - y, x2, d.h - y2)

    def center(label, x, y, size=15, bold=False, colour=INK):
        d.text(label, x, y, size, bold, colour, True)

    def disk(x, y, radius, colour):
        c.setFillColor(HexColor(colour))
        c.circle(x, d.h - y, radius, fill=1, stroke=0)

    def polygon(points, colour):
        path = c.beginPath()
        path.moveTo(points[0][0], d.h - points[0][1])
        for x, y in points[1:]:
            path.lineTo(x, d.h - y)
        path.close()
        c.setFillColor(HexColor(colour))
        c.drawPath(path, fill=1, stroke=0)

    def scene(x, y, mask=False):
        # The mask is an independent input aligned to the same illustration.
        c.saveState()
        c.translate(x, d.h - y)
        c.scale(17, 17)
        c.translate(0, -d.h)
        d.rect(0, 0, 8, 5, PALE if mask else '#DEEFF5')
        if not mask:
            disk(6.67, .78, .38, '#F4B84E')
            polygon([(0, 1.88), (1.33, .67), (3.8, 2.23), (5.88, 1.16),
                     (8, 2.34), (8, 3.65), (0, 3.65)], '#A7C8D5')
            polygon([(0, 2.61), (1.54, 1.72), (4, 3.08), (7.4, 1.88),
                     (8, 2.11), (8, 3.65), (0, 3.65)], '#719AAA')
            d.rect(0, 3.55, 8, 1.45, '#607789')
            for start in (.2, 2.34, 4.48, 6.62):
                d.rect(start, 4.65, 1.15, .085, PAPER)
        body = [(1.02, 3.9), (.98, 2.47), (1.83, 2.2), (2.73, 1.04),
                (4.84, 1.04), (5.99, 2.18), (6.84, 2.48), (7.02, 3.15),
                (7.02, 3.9)]
        polygon(body, ACCENT if mask else '#15796E')
        if not mask:
            polygon([(2.2, 2.16), (2.9, 1.23), (3.67, 1.23), (3.67, 2.16)], '#F2FAFC')
            polygon([(3.86, 2.16), (3.86, 1.23), (4.74, 1.23), (5.67, 2.16)], '#F2FAFC')
            d.rect(1.04, 2.65, .32, .33, '#FF997E')
            d.rect(6.46, 2.68, .4, .29, '#FFE797')
            d.rect(3.95, 2.55, .41, .095, '#B4E9DE')
            d.rect(1.02, 3.58, 5.99, .31, '#0D514F')
        for wheel in (2.35, 5.65):
            disk(wheel, 3.78, .62, ACCENT if mask else INK)
            if not mask:
                disk(wheel, 3.78, .3, '#C3D7DF')
        if mask:
            for k in range(1, 8):
                line(k, 0, k, 5, PAPER, .066)
            for r in range(1, 5):
                line(0, r, 8, r, PAPER, .066)
        c.restoreState()

    def cell(x, y, s, kind, erased=False):
        d.rect(x, y, s, s, {'o': ACCENT, '.': PALE, 'm': '#F7F9FA'}[kind])
        if kind == 'm':
            for f in (.33, .66, 1, 1.33, 1.66):
                u, v = min(f, 1) * s, max(f - 1, 0) * s
                line(x + v, y + u, x + u, y + v, '#647F90', 1.1)
        if erased:
            inset = s * .19
            for color, width in ((PAPER, 4.9), (CROSS, 2.6)):
                for a, b in ((inset, s - inset), (s - inset, inset)):
                    line(x + inset, y + a, x + s - inset, y + b, color, width)

    def packet_map(mid, y, pitch, drops=()):
        for r, row in enumerate(PATCH_MAP):
            for k, kind in enumerate(row):
                cell(mid + (k - 4) * pitch + .65, y + r * pitch + .65,
                     pitch - 1.3, kind, (r, k) in drops)

    def heading(n, y, title, tag=''):
        colour = BLUE if n == 1 else ACCENT
        disk(21, y, 15, colour)
        center(str(n), 21, y - 10, 19, True, PAPER)
        d.text(title, 49, y - 11, 20, True, INK)
        if tag:
            width = pdfmetrics.stringWidth(tag, 'ArialBold', 13.7)
            d.text(tag, 610 - width, y - 8, 13.7, True, colour)

    # One continuous reading direction. Only the pilot has been run.
    for a, b in [(22, 162), (162, 371), (371, 563)]:
        line(21, a + 16, 21, b - 24, '#82A3AD', 1.7)
        polygon([(16, b - 26), (26, b - 26), (21, b - 18)], '#82A3AD')
    heading(1, 22, 'Train and validate CNN-JSCC', 'COMPLETED PILOT')
    center('COCO 2017   •   256 training images   •   64 validation images   •   32 held out for testing',
           330, 48, 14.5, False, NOTE)
    for x, top, bottom in [(127, '10 epochs', 'No packet loss'),
                           (326, '20 epochs', 'Random packet loss'),
                           (530, 'Select weights', 'Lowest mean MSE')]:
        center(top, x, 79, 17, True, BLUE)
        center(bottom, x, 101, 15)
    for x1, x2 in ((203, 244), (410, 451)):
        d.arrow([(x1, 96), (x2, 96)])
    line(48, 132, 610, 132, '#BCCDD5', 1.3)

    heading(2, 162, 'Classify packets by image region', 'PLANNED EVALUATION')
    scene(59, 192)
    center('+', 226, 217, 28, True, NOTE)
    scene(258, 192, mask=True)
    d.arrow([(414, 234), (444, 234)])
    packet_map(530, 192, 17)
    for x, label in ((127, 'Input image'), (326, 'Aligned mask'), (530, 'One packet per patch')):
        center(label, x, 284, 15.5, True)
    for x, label, kind in [(66, 'Object', 'o'), (175, 'Background', '.'),
                           (331, 'Mixed', 'm'), (432, 'Erased packet', 'x')]:
        cell(x, 320, 16, '.' if kind == 'x' else kind, kind == 'x')
        d.text(label, x + 23, 319, 15, False, NOTE)

    heading(3, 371, 'Vary the location of packet losses')
    xs = (112, 257, 402, 547)
    center('Reference', xs[0], 398, 15, True, NOTE)
    center('Example with three erasures per scenario', xs[2], 398, 15, True, ACCENT)
    line(195, 406, 245, 406, ACCENT, 1.1)
    line(559, 406, 609, 406, ACCENT, 1.1)
    for x, (label, erased) in zip(xs, CASES):
        packet_map(x, 421, 15, erased)
        center(label, x, 501, 15, True)
        line(x, 524, x, 533, NOTE, 1.2)
    line(xs[0], 533, xs[-1], 533, NOTE, 1.2)
    d.arrow([(329.5, 533), (329.5, 546)])

    heading(4, 563, 'Decode all four versions with the same model')
    center('Reconstruction quality', 172, 592, 16.5, True, ACCENT)
    center('PSNR and SSIM vs. the original', 172, 616, 15)
    line(305, 592, 305, 636, '#BCCDD5', 1.3)
    center('Object detection with Faster R-CNN', 461, 592, 16.5, True, ACCENT)
    center('Recall per image and mAP per dataset', 461, 616, 15)
    d.arrow([(329.5, 637), (329.5, 651)])
    d.rect(48, 654, 562, 40, '#E6F2EF')
    center('Compare paired outcomes and assess correlations', 329, 665, 17, True, INK)
    d.finish()


def build_architecture():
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


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generate the methodology diagrams.')
    parser.add_argument('--workflow-only', action='store_true', help='Leave Figure 2 unchanged')
    args = parser.parse_args()
    build_workflow()
    if not args.workflow_only:
        build_architecture()

