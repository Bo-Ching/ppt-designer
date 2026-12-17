"""Check required visible text in its own slide, including native tables and chart data."""
import sys,json,re
from pathlib import Path
from pptx import Presentation
def norm(s):return re.sub(r'\s+',' ',str(s)).strip()
def expected(s,p):
 yield s.get('title') or p['title']
 if s.get('subtitle'):yield s['subtitle']
 def card(c):
  if c.get('title'):yield c['title']
  for k in ('body','code'):
   v=c.get(k,[])
   if isinstance(v,str):v=v.splitlines()
   yield from v
 for c in s.get('cards',[]):yield from card(c)
 for e in s.get('elements',[]):
  if e['type']=='text':yield e['text']
  if e['type'] in ('card','code'):yield from card(e)
 for c in s.get('components',[]):
  for k in ('title','text','label','value','detail'):
   if c.get(k):yield c[k]
  for k in ('items','steps','headers'):yield from c.get(k,[])
  for row in c.get('rows',[]):yield from row
  if 'body' in c or 'code' in c:
   for v in [c.get('body',[]),c.get('code',[])]:yield from (v.splitlines() if isinstance(v,str) else v)
def check(p,prs):
 issues=[]
 if len(prs.slides)!=len(p['slides']):issues.append('Slide count mismatch')
 for i,(d,s) in enumerate(zip(p['slides'],prs.slides),1):
  texts=[];charts=[]
  for shape in s.shapes:
   if shape.has_text_frame:texts.append(shape.text)
   if shape.has_table:texts.extend(c.text for row in shape.table.rows for c in row.cells)
   if shape.has_chart:charts.append(shape.chart)
  joined=norm(' '.join(texts))
  for v in expected(d,p):
   if norm(v) and norm(v) not in joined:issues.append(f'Slide {i}: missing text {v[:100]}')
  wanted=([d['chart']] if 'chart' in d else [])+[c['chart'] for c in d.get('components',[]) if c['type']=='chart']
  if len(wanted)!=len(charts):issues.append(f'Slide {i}: chart count mismatch')
  for spec,ch in zip(wanted,charts):
   if len(ch.series)!=len(spec['series']):issues.append(f'Slide {i}: chart series count mismatch');continue
   for a,b in zip(spec['series'],ch.series):
    if a['name']!=b.name or list(b.values)!=a['values']:issues.append(f'Slide {i}: chart data mismatch')
   if list(str(c.label) for c in ch.plots[0].categories)!=spec['series'][0]['labels']:issues.append(f'Slide {i}: chart labels mismatch')
  note=s.notes_slide.notes_text_frame.text
  for v in [d.get('notes',''),*d.get('sources',[])]:
   if norm(v) and norm(v) not in norm(note):issues.append(f'Slide {i}: missing notes/source {v[:100]}')
 return issues
if __name__=='__main__':
 p=json.loads(Path(sys.argv[1]).read_text());issues=check(p,Presentation(sys.argv[2]))
 result={'errors':issues,'scope':'Per-slide text presence, notes, native table cells, chart labels/values; not semantic fact checking.'}
 Path(sys.argv[3]).write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False));sys.exit(bool(issues))
