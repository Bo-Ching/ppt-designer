import json,sys,math
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
def validate(p):
 errors=[f'{list(e.absolute_path)}: {e.message}' for e in Draft202012Validator(json.loads((ROOT/'schemas/deck.schema.json').read_text())).iter_errors(p)]
 if errors:return errors
 def fail(s,msg):errors.append(f'{s}: {msg}')
 t=json.loads((ROOT/'themes'/f"{p.get('theme','technical-learning')}.json").read_text())
 W,H=p.get('width',13.333333),p.get('height',7.5)
 if abs(W-13.333333)>.001 or abs(H-7.5)>.001:fail('deck','fixed 13.333333 x 7.5 inches')
 colors={v.upper() for v in t.values() if isinstance(v,str) and len(v)==6 and all(c in '0123456789ABCDEFabcdef' for c in v)}
 modes=['strict','adaptive','custom']; mode=p.get('mode','adaptive'); ids=set()
 def check_style(s,c):
  for key in ['fill','stroke','color']:
   if key in c and c[key].upper() not in colors:fail(s,f'{key} outside approved palette')
  if 'fontFace' in c and c['fontFace'] not in (t['font'],t['codeFont']):fail(s,'unapproved font')
 def check_chart(s,c):
  for series in c['series']:
   if not series['labels'] or len(series['labels'])!=len(series['values']):fail(s,'chart length mismatch')
   if not all(math.isfinite(x) for x in series['values']):fail(s,'invalid chart value')
  if any(series['labels']!=c['series'][0]['labels'] for series in c['series']):fail(s,'chart series categories must match')
  if c.get('type') in ('pie','doughnut') and len(c['series'])!=1:fail(s,'pie requires one series')
 for i,s in enumerate(p['slides'],1):
  sid=s.get('id',f'slide-{i:03}'); l=s.get('layout','single-column'); sm=s.get('mode',mode)
  if sid in ids:fail(sid,'duplicate ID')
  ids.add(sid)
  if modes.index(sm)>modes.index(mode):fail(sid,'slide cannot escalate deck mode')
  if l not in ('title','chart','custom','components') and not s.get('cards'):fail(sid,'cards required')
  if l in ('two-column','comparison') and sm=='strict' and len(s.get('cards',[]))!=2:fail(sid,'strict requires two cards')
  expected={'title':None,'chart':'chart','custom':'elements','components':'components'}.get(l,'cards')
  for k in ('cards','chart','elements','components'):
   if k in s and k!=expected:fail(sid,f'{k} unused by {l}')
  if sm=='strict' and (l in ('custom','components') or 'columns' in s):fail(sid,'strict mode disallows custom placement and grid overrides')
  if l=='custom' and sm!='custom':fail(sid,'legacy custom elements require explicit custom mode')
  for c in s.get('cards',[]):
   check_style(sid,c)
   if sm=='strict' and ('fontSize' in c or 'fill' in c):fail(sid,'strict forbids style overrides')
   if 'code' in c and 'body' in c:fail(sid,'code and body are mutually exclusive')
  for e in s.get('elements',[]):
   check_style(sid,e);check_style(sid,e.get('options',{}))
   x,y,w,h=(e[k] for k in ('x','y','w','h'))
   if e['type']=='arrow':
    if w==h==0 or min(x,x+w)<t['margin'] or max(x,x+w)>W-t['margin'] or min(y,y+h)<1.12 or max(y,y+h)>H-.55:fail(sid,'arrow outside body')
   elif w<=0 or h<=0 or x<t['margin'] or y<1.12 or x+w>W-t['margin']+.0001 or y+h>H-.55+.0001:fail(sid,'element outside body')
   if e['type']=='text' and 'text' not in e:fail(sid,'text required')
  if 'chart' in s:check_chart(sid,s['chart'])
  boxes=[]
  for c in s.get('components',[]):
   if ('region' in c)==('box' in c):fail(sid,'exactly one region or box required');continue
   if 'box' in c:
    if sm!='custom':fail(sid,'absolute component boxes require custom mode')
    x,y,w,h=(c['box'][k] for k in ('x','y','w','h'))
   else:
    r=c['region'];g=t['gap']; dx=(W-2*t['margin']-11*g)/12;dy=(H-.55-1.12-11*g)/12
    x=t['margin']+r['col']*(dx+g);y=1.12+r['row']*(dy+g);w=r['colSpan']*(dx+g)-g;h=r['rowSpan']*(dy+g)-g
   if w<.8 or h<.5 or x<t['margin']-.0001 or y<1.12-.0001 or x+w>W-t['margin']+.0001 or y+h>H-.55+.0001:fail(sid,'invalid component region')
   min_h={'card':1.2,'code-block':1.1,'text':.5,'bullet-list':.9,'kpi':1.6,'process-flow':.75,'table':.7,'chart':1.8}[c['type']]
   if h<min_h:fail(sid,'component height too small')
   if c['type']=='process-flow' and (w-.35*(len(c['steps'])-1))/len(c['steps'])<.8:fail(sid,'process step too narrow')
   if c['type']=='table' and h<.35*(len(c['rows'])+1):fail(sid,'table region too short')
   for X,Y,U,V in boxes:
    if min(x+w,X+U)-max(x,X)>0.001 and min(y+h,Y+V)-max(y,Y)>0.001:fail(sid,'component regions overlap')
   boxes.append((x,y,w,h))
   if c['type']=='chart':check_chart(sid,c['chart'])
   if c['type']=='table' and any(len(row)!=len(c['headers']) for row in c['rows']):fail(sid,'table row length mismatch')
 return errors
if __name__=='__main__':
 try:errors=validate(json.loads(Path(sys.argv[1]).read_text(encoding='utf8'),parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x))))
 except Exception as e:errors=[str(e)]
 print(json.dumps({'errors':errors},ensure_ascii=False));sys.exit(bool(errors))
