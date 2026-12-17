"""Run after successful build and actual visual review. Negative publication checks."""
import sys,json,subprocess,tempfile,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
 w=Path(tmp)
 b=w/'builds/v001';b.parent.mkdir();shutil.copytree(src,b)
 def reject(name,review=None):
  args=[sys.executable,str(R/'scripts/build.py'),str(b/'plan.json'),str(w),'--publish',str(b)]
  if review:args+=['--review',str(review)]
  p=subprocess.run(args,capture_output=True,text=True);assert p.returncode!=0,(name,p.stdout);print(name,'rejected')
 m=json.loads((b/'manifest.json').read_text())
 r=w/'review.json'
 reject('missing review')
 review={'hash':m['hashes']['deck.pptx'],'approved':True,'reviewedSlides':[],'warningDisposition':{}}
 r.write_text(json.dumps(review));reject('incomplete review',r)
 review['reviewedSlides']=list(range(1,m['slides']+1))
 review['hash']='bad';r.write_text(json.dumps(review));reject('wrong hash',r)
 review['hash']=m['hashes']['deck.pptx'];review['warningDisposition']={'999':'extra'};r.write_text(json.dumps(review));reject('invalid warning disposition',r)
 review['warningDisposition']={};r.write_text(json.dumps(review))
 (b/'deck.pptx').write_bytes((b/'deck.pptx').read_bytes()+b'tamper');reject('tampered PPTX',r)
 shutil.copy2(src/'deck.pptx',b/'deck.pptx')
 (b/'preview/slide-001.png').unlink();reject('missing preview',r)
 shutil.copy2(src/'preview/slide-001.png',b/'preview/slide-001.png')
 m['policy']={};(b/'manifest.json').write_text(json.dumps(m));reject('policy mismatch',r)
print('7 gate rejection scenarios passed')
