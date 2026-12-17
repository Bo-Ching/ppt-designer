import argparse,json,sys,subprocess,os
from pathlib import Path
from pptx import Presentation
from PIL import ImageFont
p=argparse.ArgumentParser();p.add_argument('pptx');p.add_argument('--theme');p.add_argument('--report');a=p.parse_args();r=Presentation(a.pptx);issues=[]
rules=json.loads((Path(__file__).resolve().parents[1]/'config/lint-rules.json').read_text())
def issue(level,page,msg):
 prefixes={'Out of bounds':'out-of-bounds','Shadow':'shadow','Possible overlap':'overlap','Estimated text overflow':'overflow','Possible horizontal overflow':'overflow','Connector':'connector','Non-theme':'color','Font measurement':'font-unavailable','Font too small':'font-size','Aspect ratio':'aspect-ratio','Unapproved font':'font'}
 rule=next((v for k,v in prefixes.items() if msg.startswith(k)),'other');level=rules.get(rule,level)
 if rule in ('out-of-bounds','shadow','aspect-ratio','font','color','font-size'):level='error'
 if level!='off':issues.append(dict(level=level,page=page,rule=rule,message=msg))
if abs(r.slide_width/r.slide_height-16/9)>.01:issue('error',0,'Aspect ratio not 16:9')
def box(s):return tuple(v/914400 for v in (s.left,s.top,s.width,s.height))
def contains(a,b):return a[0]<=b[0]+.015 and a[1]<=b[1]+.015 and a[0]+a[2]>=b[0]+b[2]-.015 and a[1]+a[3]>=b[1]+b[3]-.015
from functools import lru_cache
@lru_cache(None)
def font(name,size):
 try:
  f=subprocess.check_output(['fc-match','-f','%{file}',name],text=True);return ImageFont.truetype(f,size)
 except Exception:return None
for n,slide in enumerate(r.slides,1):
 shapes=list(slide.shapes);W=r.slide_width/914400;H=r.slide_height/914400
 for s in shapes:
  x,y,w,h=box(s)
  if min(x,y)<-.015 or x+w>W+.015 or y+h>H+.015:issue('error',n,f'Out of bounds: {s.name}')
  if s._element.xpath('.//a:outerShdw | .//a:innerShdw'):issue('error',n,f'Shadow: {s.name}')
  if s.has_text_frame and s.text.strip():
   tf=s.text_frame;avail=(s.width-tf.margin_left-tf.margin_right)/914400*144;height=(s.height-tf.margin_top-tf.margin_bottom)/914400*144;needed=0
   for par in tf.paragraphs:
    if not par.text:continue
    run=next(iter(par.runs),None);sz=(run.font.size if run else None) or par.font.size;size=sz.pt if sz else 18;
    for rr in par.runs:
     if rr.font.size and rr.font.size.pt<9:issue('error',n,f'Font too small: {rr.font.size.pt}pt')
    if size<9:issue('warning',n,f'Font too small: {size}pt')
    name=(run.font.name if run else None) or par.font.name or 'Microsoft JhengHei';f=font(name,round(size*2));
    if not f:issue('warning',n,f'Font measurement unavailable: {name}');continue
    lines=1;line=''
    for c in par.text:
     if c=='\v' or (line and f.getlength(line+c)>avail):lines+=1;line='' if c=='\v' else c
     else:line+=c
    needed+=lines*size*2*1.12
    if tf.word_wrap is False and f.getlength(par.text)>avail*1.03:issue('warning',n,f'Possible horizontal overflow: {s.text[:60]}')
   if needed>height*1.08:issue('warning',n,f'Estimated text overflow: {s.text[:60]} ({needed:.0f}>{height:.0f}px)')
 for i,s in enumerate(shapes):
  for q in shapes[i+1:]:
   b,c=box(s),box(q);ix=min(b[0]+b[2],c[0]+c[2])-max(b[0],c[0]);iy=min(b[1]+b[3],c[1]+c[3])-max(b[1],c[1]);
   if ix>.035 and iy>.035:
    # Background containment is permitted only when containing object has no text.
    if (contains(b,c) and not (s.has_text_frame and s.text.strip())) or (contains(c,b) and not(q.has_text_frame and q.text.strip())):continue
    issue('warning',n,f'Possible overlap: {s.name} / {q.name}')
 # connector vs unrelated text or shapes (axis-aligned line segment test)
 for s in shapes:
  if s._element.tag.endswith('cxnSp'):
   x,y,w,h=box(s)
   for q in shapes:
    if q==s:continue
    bx,by,bw,bh=box(q)
    if contains((bx,by,bw,bh),(x,y,w,h)):continue
    if abs(h)<.015 and by+.02<y<by+bh-.02 and min(x+w,bx+bw)-max(x,bx)>.04:issue('warning',n,f'Connector crosses {q.name}')
    if abs(w)<.015 and bx+.02<x<bx+bw-.02 and min(y+h,by+bh)-max(y,by)>.04:issue('warning',n,f'Connector crosses {q.name}')
 if a.theme:
  t=json.loads((Path(__file__).parent.parent/'themes'/f'{a.theme}.json').read_text());allowed={v for v in t.values() if isinstance(v,str) and len(v)==6 and all(c in '0123456789ABCDEF' for c in v)}
  for face in set(slide._element.xpath('.//a:latin/@typeface'))-{t['font'],t['codeFont']}:
   if not face.startswith('+'):issue('error',n,f'Unapproved font: {face}')
  for c in set(slide._element.xpath('.//a:srgbClr/@val'))-allowed:issue('warning',n,f'Non-theme explicit color: {c}')
report={'slides':len(r.slides),'issues':issues,'limitations':'Approximate text metrics; containment heuristic; axis-aligned connectors only; no inherited styles or complex group analysis. Visual review required.'};print(json.dumps(report,ensure_ascii=False,indent=2));
if a.report:Path(a.report).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
sys.exit(1 if any(i['level']=='error' for i in issues) else 0)
