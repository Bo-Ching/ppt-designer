import subprocess,sys,tempfile,json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
 d=Path(d);plan=json.loads((root/'examples/demo.json').read_text())
 for theme in ('technical-learning','corporate-report'):
  plan['theme']=theme;(d/'plan.json').write_text(json.dumps(plan));out=d/(theme+'.pptx')
  subprocess.run(['node',str(root/'scripts/generate.js'),str(d/'plan.json'),str(out)],check=True)
  assert len(Presentation(out).slides)==5
  subprocess.run([sys.executable,str(root/'scripts/validate.py'),str(out),'--theme',theme],check=True)
 r=Presentation();s=r.slides.add_slide(r.slide_layouts[6]);s.shapes.add_textbox(Inches(20),Inches(1),Inches(1),Inches(1));bad=d/'bad.pptx';r.save(bad)
 assert subprocess.run([sys.executable,str(root/'scripts/validate.py'),str(bad)]).returncode==1
print('Smoke tests passed')
