from pathlib import Path
from io import BytesIO
import hashlib,pymupdf as fitz
from PIL import Image,ImageOps,ImageDraw
def open_document(data,name,password=''):
 if Path(name).suffix.lower()=='.pdf':
  d=fitz.open(stream=data,filetype='pdf')
  if d.needs_pass and (not password or d.authenticate(password)<=0):d.close();raise ValueError('El PDF requiere una contraseña válida.')
  n=d.page_count;d.close();return {'kind':'pdf','bytes':data,'password':password,'pages':n,'name':name,'hash':hashlib.sha256(data).hexdigest()}
 im=ImageOps.exif_transpose(Image.open(BytesIO(data))).convert('RGB');q=BytesIO();im.save(q,'PNG');return {'kind':'image','bytes':q.getvalue(),'password':'','pages':1,'name':name,'hash':hashlib.sha256(data).hexdigest()}
def _pdf(doc):
 d=fitz.open(stream=doc['bytes'],filetype='pdf')
 if d.needs_pass:d.authenticate(doc['password'])
 return d
def render(doc,page,zoom=1.4):
 if doc['kind']=='image':return Image.open(BytesIO(doc['bytes'])).convert('RGB')
 d=_pdf(doc);p=d[page].get_pixmap(matrix=fitz.Matrix(zoom,zoom),alpha=False);d.close();return Image.frombytes('RGB',(p.width,p.height),p.samples)
def page_size(doc,page):
 if doc['kind']=='image':return Image.open(BytesIO(doc['bytes'])).size
 d=_pdf(doc);r=d[page].rect;d.close();return r.width,r.height
def words(doc,page):
 if doc['kind']!='pdf':return []
 d=_pdf(doc);a=d[page].get_text('words');d.close();return [dict(x0=x[0],y0=x[1],x1=x[2],y1=x[3],text=x[4]) for x in a]
def mark(doc,page,table=None,column=None,cell=None):
 im=render(doc,page);w,h=page_size(doc,page);sx=im.width/w;sy=im.height/h;g=ImageDraw.Draw(im)
 for r,c,width in [(table,'blue',2),(column,'orange',2),(cell,'red',2)]:
  if r:g.rectangle((r[0]*sx,r[1]*sy,r[2]*sx,r[3]*sy),outline=c,width=width)
 return im
