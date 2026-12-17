"""Positive and negative tests for the public plan/gate contract."""
import copy,json,runpy,subprocess,sys,tempfile,os
from pathlib import Path
from pptx import Presentation
R=Path(__file__).resolve().parents[1]
validate=runpy.run_path(str(R/'scripts/validate-plan.py'))['validate']
p=json.loads((R/'examples/technical-learning-enterprise.json').read_text())
for name in ('technical-learning-enterprise','corporate-report-enterprise','custom-single','demo','technical-learning-single','technical-learning-multi','corporate-report-single','corporate-report-multi'):
 q=json.loads((R/'examples'/f'{name}.json').read_text()); assert not validate(q),(name,validate(q))
mutations={
 'unknown property':lambda q:q.update(js='evil'),
 'theme override':lambda q:q.update(themeOverrides={'primary':'FF0000'}),
 'overlapping regions':lambda q:q['slides'][0]['components'][2].update(region=q['slides'][0]['components'][1]['region']),
 'unapproved component':lambda q:q['slides'][0]['components'][0].update(type='arbitrary'),
 'strict component layout':lambda q:q.update(mode='strict'),
 'mode escalation':lambda q:q['slides'][0].update(mode='custom'),
 'absolute positioning in adaptive':lambda q:(q['slides'][0]['components'][0].pop('region'),q['slides'][0]['components'][0].update(box={'x':1,'y':2,'w':10,'h':2})),
 'table mismatch':lambda q:q['slides'][1]['components'][1]['rows'].append(['bad']),
 'chart mismatch':lambda q:q['slides'][1]['components'][2]['chart']['series'][0].update(values=[1]),
 'duplicate id':lambda q:q['slides'][1].update(id=q['slides'][0]['id']),
 'tiny KPI':lambda q:q['slides'][1]['components'][0]['region'].update(rowSpan=1),
 'wrong dimensions':lambda q:q.update(width=8),
}
for name,mutate in mutations.items():
 q=copy.deepcopy(p);mutate(q);assert validate(q),name
legacy=json.loads((R/'examples/demo.json').read_text())
for key,value in [('fill','123456'),('fontSize',2)]:
 q=copy.deepcopy(legacy);next(s for s in q['slides'] if s.get('cards'))['cards'][0][key]=value;assert validate(q),key
env={**os.environ,'PPTX_PYTHON':sys.executable}
def run(*args): return subprocess.run([str(a) for a in args],cwd=R,env=env,capture_output=True,text=True)
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);out=d/'one.pptx'
 r=run('node',R/'scripts/generate.js',R/'examples/technical-learning-enterprise.json',out,'--slide','metrics');assert r.returncode==0,r.stderr
 assert len(Presentation(out).slides)==1
 r=run('node',R/'scripts/generate.js',R/'examples/technical-learning-enterprise.json',out,'--slide','missing');assert r.returncode!=0
 # Reject an attempt to build an invalid plan.
 bad=d/'bad.json';bad.write_text(json.dumps({'slides':[]}))
 assert run(sys.executable,R/'scripts/build.py',bad,d/'work').returncode!=0
 # Reject publishing an unbuilt directory.
 assert run(sys.executable,R/'scripts/build.py',bad,d/'work','--publish',d/'work/builds/v001').returncode!=0
print(f'Enterprise tests passed: 8 positive plans, {len(mutations)+2} negative plans, per-slide generation, invalid build and unbuilt publish.')
