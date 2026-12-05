from pathlib import Path
from io import BytesIO
import re
import pdfplumber
from pypdf import PdfReader,PdfWriter
from pypdf.generic import ContentStream,NameObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
import pypdfium2 as pdfium
src=Path('Presentaciones/Suarez-Chunchi-Actividades/Cronograma_OpenProject.pdf')
out=Path('output/pdf/Gantt_Chart_English.pdf');out.parent.mkdir(parents=True,exist_ok=True)
labels=[
'Phase 1: Communication system implementation',
'Implement the CNN-JSCC transmission architecture',
'Train the encoder and decoder',
'Validate operation with and without packet loss',
'Phase 2: Data and scenario preparation',
'Prepare images, semantic masks and annotations',
'Classify packets by their source region',
'Configure reproducible packet-loss scenarios',
'Phase 3: System performance evaluation',
'Establish detection and reconstruction baselines',
'Measure reconstruction quality using PSNR and SSIM',
'Measure detection performance using mAP and Recall',
'Phase 4: Comparison, statistical analysis and closure',
'Compare reconstruction and detection metrics',
'Estimate visual-quality and Recall associations',
'Representative-case report and interpretation']
reader=PdfReader(src); writer=PdfWriter()
with pdfplumber.open(src) as source:
 for i,sp in enumerate(source.pages):
  page=reader.pages[i]; stream=ContentStream(page.get_contents(),reader)
  kept=[];inside=False
  for args,op in stream.operations:
   if op==b'BT':inside=True;continue
   if op==b'ET':inside=False;continue
   if not inside:kept.append((args,op))
  stream.operations=kept;page[NameObject('/Contents')]=stream
  buf=BytesIO(); c=canvas.Canvas(buf,pagesize=(sp.width,sp.height))
  def draw(t,x,top,size=8,bold=False,maxwidth=None):
   font='Helvetica-Bold' if bold else 'Helvetica'
   if maxwidth:
    size=min(size,maxwidth/stringWidth(t,font,1))
   assert size>=5, (t,size)
   c.setFont(font,size);c.setFillColorRGB(0,0,0);c.drawString(x,sp.height-top-size*.88,t)
  words=sp.extract_words(extra_attrs=['fontname','size'])
  for w in words:
   # Replace task column, title and centered footer separately.
   if i==0 and w['x0']<228 and 98<w['top']<416:continue
   if i==0 and w['x0']<228 and 74<w['top']<86:continue
   if w['top']>550 and 250<w['x0']<600:continue
   t='Jan' if w['text']=='Ene' else w['text']
   draw(t,w['x0'],w['top'],w['size'],'Bold' in w['fontname'])
  if i==0:
   draw('Gantt Chart',39,75.4,10,True)
   lines=[l for l in sp.extract_text_lines() if l['x0']<50 and 98<l['top']<416]
   assert len(lines)==32
   for j,line in enumerate(lines):
    if j%2==0:
     ident=re.search(r'#(\d+)',line['text'])[1]
     dates=re.findall(r'\d{2}\.\d{2}\.\d{4}',line['text'])
     summary='Summary task' if ident in ['50','51','52','53'] else 'Task'
     meta=f'{summary} #{ident} | New | '+ ' - '.join(dates)
     draw(meta,39,line['top'],5,maxwidth=185)
    else:draw(labels[j//2],39,line['top'],8,bold=labels[j//2].startswith('Phase'),maxwidth=185)
  footer='Gantt Chart';c.setFont('Helvetica',8);c.drawCentredString(sp.width/2,sp.height-566.5,footer)
  c.save();overlay=PdfReader(BytesIO(buf.getvalue())).pages[0];page.merge_page(overlay);writer.add_page(page)
writer.add_metadata({'/Title':'Gantt Chart - English Translation','/Subject':'English translation of the original OpenProject schedule','/Author':'Sebastian Patricio Chunchi Castillo and Edgar Joel Suarez Jaigua'})
with out.open('wb') as f:writer.write(f)
r=PdfReader(out);text='\n'.join(p.extract_text() for p in r.pages)
assert len(r.pages)==2
assert all(x in text for x in labels)
assert 'Ene' not in text and 'Nuevo' not in text and 'Diagrama' not in text
# All source date ranges and task IDs are retained.
old='\n'.join(p.extract_text() for p in PdfReader(src).pages)
for token in re.findall(r'\d{2}\.\d{2}\.\d{4}|#\d+',old):assert token in text,token
render=pdfium.PdfDocument(out)
for i,p in enumerate(render):p.render(scale=2).to_pil().save(Path('tmp/pdfs/gantt_english')/f'english-{i+1}.png')
print(str(out.resolve()));print('2 pages; English labels, task IDs and original dates verified.')
