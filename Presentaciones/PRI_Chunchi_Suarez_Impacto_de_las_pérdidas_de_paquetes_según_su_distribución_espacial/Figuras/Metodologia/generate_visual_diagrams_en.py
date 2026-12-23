from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdfium
import math
OUT = Path(__file__).resolve().parent
TMP = Path('tmp/pdfs/arquitectura_20261223')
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


def drawing_tools(d):
    """Shared illustration, typography and vertical flow for both figures."""
    c = d.c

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

    def heading(n, y, title, tag=''):
        colour = BLUE if n == 1 else ACCENT
        disk(21, y, 15, colour)
        center(str(n), 21, y - 10, 19, True, PAPER)
        d.text(title, 49, y - 11, 20, True, INK)
        if tag:
            width = pdfmetrics.stringWidth(tag, 'ArialBold', 13.7)
            d.text(tag, 610 - width, y - 8, 13.7, True, colour)

    def guide(stops):
        for a, b in zip(stops, stops[1:]):
            line(21, a + 16, 21, b - 24, '#82A3AD', 1.7)
            polygon([(16, b - 26), (26, b - 26), (21, b - 18)], '#82A3AD')

    return line, center, polygon, scene, heading, guide


def build_workflow():
    for (_, drops), eligible in zip(CASES, ('', 'o', '.', 'o.m')):
        assert len(drops) == len(set(drops)) == (3 if eligible else 0)
        assert all(PATCH_MAP[r][k] in eligible for r, k in drops)

    d = Diagram('experimental_workflow_en', 700)
    c = d.c
    c.setTitle('From pilot training to a controlled comparison of spatial packet loss')
    c.setSubject('Schematic comparison of three packet erasure patterns and a loss-free reference')

    line, center, _, scene, heading, guide = drawing_tools(d)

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

    guide((22, 162, 371, 563))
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


# The figure illustrates the float32 CNN-JSCC pilot in the report.
# Track the same three packets from the selected row to the decoder.
GRID = 16
ROW, COLUMN = 7, 7
ERASED_ID = ROW * GRID + COLUMN
TRACED = (ERASED_ID - 1, ERASED_ID, ERASED_ID + 1)


def build_architecture():
    d = Diagram('system_architecture_en', 773)
    c = d.c
    c.setTitle('CNN-JSCC pilot: from image patches to packet loss and reconstruction')
    c.setSubject('Illustration of the encoder, packet erasure channel, receiver and spatial decoder')
    line, center, _, scene, heading, guide = drawing_tools(d)
    missing = '#FCECE6'
    light = '#E6F2EF'
    guide((22, 214, 384, 552))

    def image_example(cx, top, side, gridded=False):
        # Extend the sky and road of the scene in Figure 1 to a square.
        left = cx - side / 2
        c.saveState()
        c.translate(left, d.h - top)
        c.scale(side / 136, side / 136)
        c.translate(0, -d.h)
        d.rect(0, 0, 136, 136, '#DEEFF5')
        d.rect(0, 104, 136, 32, '#607789')
        scene(0, 26)
        c.restoreState()
        if gridded:
            step = side / GRID
            for k in range(1, GRID):
                p = k * step
                line(left + p, top, left + p, top + side, PAPER, .52)
                line(left, top + p, left + side, top + p, PAPER, .52)
            for packet_id in TRACED:
                row, col = divmod(packet_id, GRID)
                x, y = left + step * col, top + step * row
                d.rect(x, y, step, step, '#FFE3A6', stroke=INK)

    def payload(x, y, width, height, packet_id, colour):
        # An illustrative fingerprint, identical at both ends of a surviving link.
        profile = (4, 8, 5, 10, 6, 4, 7, 5, 9, 6, 10, 5)
        for j in range(12):
            v = height * profile[(j + packet_id) % 12] / 10
            d.rect(x + j * width / 12, y - v / 2, width / 16, v, colour)

    def packet(x, y, packet_id, received=False):
        col = ACCENT if received else BLUE
        d.rect(x, y - 12, 163, 24, PAPER, stroke=col)
        d.rect(x, y - 12, 49, 24, col)
        center(str(packet_id), x + 24.5, y - 8.7, 16, True, PAPER)
        payload(x + 58, y, 98, 15, packet_id, INK)

    def feature_maps(cx, y, sizes, colours):
        for i, (h, col) in enumerate(zip(sizes, colours)):
            x = cx + (i - (len(sizes) - 1) / 2) * 30
            for shift in (6, 3, 0):
                d.rect(x - 13 + shift, y - h / 2 - shift, 23, h, col, PAPER)

    heading(1, 22, 'Encode each patch into one packet', 'CNN-JSCC PILOT')
    image_example(121, 44, 96, True)
    d.arrow([(180, 92), (212, 92)])
    feature_maps(291, 95, (74, 56, 38, 23), ('#BCD9E7', '#85B8CD', '#488DAE', BLUE))
    d.arrow([(363, 92), (394, 92)])
    center('Packet example', 508, 47, 16, True, BLUE)
    d.rect(407, 72, 100, 57, BLUE)
    d.rect(507, 72, 102, 57, '#E3F0F6')
    for x, field, value in zip((423, 456, 491), ('ID', 'Row', 'Col'), (ERASED_ID, ROW, COLUMN)):
        center(field, x, 78, 13.8, False, PAPER)
        center(str(value), x, 102, 16, True, PAPER)
    center('64 float32', 558, 78, 15, True, INK)
    payload(518, 111, 82, 17, ERASED_ID, BLUE)
    for x, title, detail in [(121, '256 × 256 RGB', '256 patches, 16 × 16 px'),
                             (291, 'Shared CNN encoder', '16 and 32 filters'),
                             (508, '12 B header + 256 B payload', '256 equal-size packets')]:
        center(title, x, 148, 15.2, True)
        center(detail, x, 169, 14.5, False, NOTE)
    line(48, 191, 610, 191, '#BCCDD5', 1.3)

    heading(2, 214, 'Transmit through the erasure channel',
            f'IDs {TRACED[0]} to {TRACED[-1]}')
    for col in range(3):
        d.rect(476 + col * 10, 209, 10, 10, '#FFE3A6', stroke=INK)
    for x, title in [(134, 'Sent packets'), (330, 'Random erasure'), (526, 'Received packets')]:
        center(title, x, 238, 15.5, True)
    for i, ident in enumerate(TRACED):
        y = 275 + i * 32
        packet(52, y, ident)
        if ident == ERASED_ID:
            line(228, y, 274, y)
            line(276, y - 6, 288, y + 6, CROSS, 3.1)
            line(276, y + 6, 288, y - 6, CROSS, 3.1)
            center('Erased', 329, y - 9, 16, True, CROSS)
            d.rect(445, y - 12, 163, 24, missing)
            center('Missing', 526, y - 8, 15, True, CROSS)
        else:
            line(228, y, 277, y)
            center('Intact', 329, y - 8, 15, True, ACCENT)
            d.arrow([(381, y), (433, y)])
            packet(445, y, ident, received=True)

    heading(3, 384, 'Restore positions by packet ID', '3 × 3 GRID DETAIL')
    centers = (134, 330, 526)
    for x, title in zip(centers, ('Packet positions', 'Latent vectors', 'Reception mask')):
        center(title, x, 410, 15.5, True, INK)
    for row in range(3):
        for col in range(3):
            ident = ERASED_ID + (row - 1) * GRID + col - 1
            lost = ident == ERASED_ID
            y = 443 + 24 * row
            for field, cx in enumerate(centers):
                x = cx + 46 * (col - 1)
                bg = missing if lost else (light if row == 1 else '#EDF3F6')
                fg = CROSS if lost else (ACCENT if row == 1 else NOTE)
                d.rect(x - 22, y - 11, 44, 22, bg)
                if field == 1 and not lost:
                    payload(x - 17, y, 35, 12, ident, fg)
                else:
                    text = (str(ident), '0…0', '0' if lost else '1')[field]
                    center(text, x, y - 8.5, 15, row == 1, fg)
    d.arrow([(214, 467), (251, 467)])
    center('+', 428, 451, 28, True, NOTE)
    for x, label in zip(centers, ('IDs in row order', 'Missing vector → zeros', '1 received, 0 missing')):
        center(label, x, 510, 14.5, False, NOTE)

    heading(4, 552, 'Reconstruct the image with the spatial decoder')
    for i in range(4):
        x, y = 83 + i * 6, 599 - i * 6
        d.rect(x, y, 62, 62, ('#ABCFDE', '#6FA6BD', BLUE, ACCENT)[i], PAPER)
    # The front plane is the complete reception mask shown in detail above.
    pitch = 62 / GRID
    d.rect(x + COLUMN * pitch, y + ROW * pitch, pitch, pitch, missing, CROSS)
    for k in range(1, GRID):
        line(x + pitch*k, y, x + pitch*k, y + 62, PAPER, .45)
        line(x, y + pitch*k, x + 62, y + pitch*k, PAPER, .45)
    d.arrow([(185, 620), (239, 620)])
    feature_maps(330, 623, (24, 40, 58, 76),
                 (BLUE, '#4685A6', '#6DA9B7', '#98C8C5'))
    d.arrow([(419, 620), (473, 620)])
    image_example(536, 577, 86)
    for x, title, detail in [(125, '16 × 16 × 65 input', '64 features + 1 mask'),
                             (330, '4 upsampling stages', 'Transposed conv. + sigmoid'),
                             (536, '256 × 256 RGB', 'Schematic output')]:
        center(title, x, 670, 15.5, True)
        center(detail, x, 691, 14.5, False, NOTE)
    # Only the evaluation branch uses the reference image.
    d.rect(188, 722, 283, 46, light, stroke=ACCENT, dash=True)
    center('Planned evaluation', 329.5, 725, 16, True, ACCENT)
    center('PSNR / SSIM and Faster R-CNN', 329.5, 746, 14.5, False, INK)
    center('Original image', 105, 736, 15, True)
    d.arrow([(164, 745), (186, 745)], dash=True)
    d.arrow([(536, 713), (536, 745), (473, 745)], dash=True)
    d.finish()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generate the methodology diagrams.')
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--workflow-only', action='store_true', help='Leave Figure 2 unchanged')
    choice.add_argument('--architecture-only', action='store_true', help='Leave Figure 1 unchanged')
    args = parser.parse_args()
    if not args.architecture_only:
        build_workflow()
    if not args.workflow_only:
        build_architecture()

