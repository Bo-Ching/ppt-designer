import runpy,json,copy
from pathlib import Path
r=Path(__file__).resolve().parents[1];v=runpy.run_path(str(r/'scripts/validate-plan.py'))['validate'];p=json.loads((r/'examples/demo.json').read_text());assert not v(p)
for mutate in [lambda q:q.update(theme='missing'),lambda q:q['slides'][0].update(layout='unknown'),lambda q:q['slides'][1].update(cards=[]),lambda q:q['slides'][0].update(id='slide-002')]:
 q=copy.deepcopy(p);mutate(q);assert v(q)
print('Plan tests passed')
