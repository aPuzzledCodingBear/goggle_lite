"""Write standard 3MF colors, with no sliced paths or Bambu/AMS settings."""
from pathlib import Path
import zipfile,struct,xml.etree.ElementTree as E
P=Path(__file__).resolve().parents[1]
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
def mesh(f):
 b=f.read_bytes();n=struct.unpack_from('<I',b,80)[0]
 assert len(b)==84+50*n
 V=[]; loc={};F=[]
 for i in range(n):
  x=struct.unpack_from('<12fH',b,84+i*50)
  ff=[]
  for p in (3,6,9):
   q=tuple(round(v,5) for v in x[p:p+3])
   if q not in loc:loc[q]=len(V);V.append(q)
   ff.append(loc[q])
  assert len(set(ff))==3
  F.append(ff)
 return V,F
def make(out,specs):
 m=E.Element('model',{'unit':'millimeter','xmlns':NS})
 rr=E.SubElement(m,'resources');b=E.SubElement(rr,'basematerials',{'id':'1'})
 for name,c in [('White','#F5F4EF'),('Red','#CA182E'),('Black','#24272C')]:
  E.SubElement(b,'base',{'name':name,'displaycolor':c})
 build=E.SubElement(m,'build')
 x=y=8;row=0
 for i,(f,col) in enumerate(specs,2):
  v,faces=mesh(f)
  lo=[min(t[k] for t in v) for k in range(3)];hi=[max(t[k] for t in v) for k in range(3)];w,h=[hi[k]-lo[k] for k in (0,1)]
  if x+w>248:
   x=8;y+=row+8;row=0
  assert y+h<248
  o=E.SubElement(rr,'object',{'id':str(i),'type':'model','name':f.stem,'pid':'1','pindex':str(col)})
  o=E.SubElement(o,'mesh');a=E.SubElement(o,'vertices');b=E.SubElement(o,'triangles')
  for xx,yy,zz in v:E.SubElement(a,'vertex',{'x':str(xx),'y':str(yy),'z':str(zz)})
  for aa,bb,cc in faces:E.SubElement(b,'triangle',{'v1':str(aa),'v2':str(bb),'v3':str(cc)})
  E.SubElement(build,'item',{'objectid':str(i),'transform':f'1 0 0 0 1 0 0 0 1 {x-lo[0]:.5f} {y-lo[1]:.5f} {-lo[2]:.5f}'})
  print(out,f.name,tuple(round(t,2) for t in [x,y,w,h]))
  x+=w+8;row=max(row,h)
 with zipfile.ZipFile(P/out,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(m,encoding='utf-8',xml_declaration=True))
 with zipfile.ZipFile(P/out) as z:
  assert not z.testzip()
  root=E.fromstring(z.read('3D/3dmodel.model'))
  assert len(root.findall(f'{{{NS}}}build/{{{NS}}}item'))==len(specs)
if __name__=='__main__':
 groups=[sorted((P/n).glob('*.stl')) for n in ['01-Wearable-White','02-Wearable-Red','03-Control-Box-Black']]
 make('Wearable-R6-White-Red.3mf',[(f,i) for i,R in enumerate(groups[:2]) for f in R])
 make('Control-Box-C0-Black.3mf',[(f,2) for f in groups[2]])
