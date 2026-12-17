import argparse,subprocess,sys,json,hashlib,shutil,os
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def run(*args):subprocess.run([str(a) for a in args],check=True,cwd=R,env={**os.environ,'PPTX_PYTHON':sys.executable})
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,data):p.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def policy():
 dirs=['config','themes','schemas','lib','scripts'];return {str(p.relative_to(R)):digest(p) for d in dirs for p in sorted((R/d).glob('*')) if p.is_file()}
def lint(b,p):
 run(sys.executable,R/'scripts/validate-plan.py',b/'plan.json')
 run(sys.executable,R/'scripts/validate.py',b/'deck.pptx','--theme',p.get('theme','technical-learning'),'--report',b/'qa.json')
 run(sys.executable,R/'scripts/content-qa.py',b/'plan.json',b/'deck.pptx',b/'content-qa.json')
a=argparse.ArgumentParser();a.add_argument('plan',type=Path);a.add_argument('workspace',type=Path);a.add_argument('--publish',type=Path);a.add_argument('--review',type=Path);args=a.parse_args()
w=args.workspace.resolve();w.mkdir(parents=True,exist_ok=True)
if args.publish:
 b=args.publish.resolve()
 if b.parent!=w/'builds' or not b.name.startswith('v'):raise SystemExit('Publish only this workspace build')
 m=json.loads((b/'manifest.json').read_text());r=json.loads(args.review.read_text()) if args.review else {}
 if m['status']!='awaiting-review' or m['policy']!=policy() or any(not (b/k).is_file() or digest(b/k)!=v for k,v in m['hashes'].items()):raise SystemExit('Build or policy evidence changed')
 expected={'deck.pptx','plan.json','qa.json','content-qa.json',*(f'preview/slide-{i:03}.png' for i in range(1,m['slides']+1))}
 if not expected.issubset(m['hashes']):raise SystemExit('Missing required evidence')
 qa=json.loads((b/'qa.json').read_text())
 warnings={str(i) for i,v in enumerate(qa['issues']) if v['level']=='warning'}
 dispositions=r.get('warningDisposition',{})
 if r.get('hash')!=m['hashes']['deck.pptx'] or r.get('approved') is not True or set(r.get('reviewedSlides',[]))!=set(range(1,m['slides']+1)) or not isinstance(dispositions,dict) or set(dispositions)!=warnings or not all(isinstance(v,str) and v.strip() for v in dispositions.values()):raise SystemExit('Complete slide review and per-warning disposition required')
 # Repeat deterministic checks, independent of prior report declarations.
 p=json.loads((b/'plan.json').read_text())
 run(sys.executable,R/'scripts/validate-plan.py',b/'plan.json')
 run(sys.executable,R/'scripts/validate.py',b/'deck.pptx','--theme',p.get('theme','technical-learning'))
 run(sys.executable,R/'scripts/content-qa.py',b/'plan.json',b/'deck.pptx',w/'publish-content-check.json')
 dest=w/'published'/b.name;dest.mkdir(parents=True,exist_ok=False);shutil.copytree(b,dest,dirs_exist_ok=True);shutil.copy2(args.review,dest/'review.json');print(dest/'deck.pptx');sys.exit(0)
plan=args.plan.resolve();run(sys.executable,R/'scripts/validate-plan.py',plan);p=json.loads(plan.read_text())
for i,s in enumerate(p['slides'],1):s.setdefault('id',f'slide-{i:03}')
builds=w/'builds';builds.mkdir(exist_ok=True);n=1
while (builds/f'v{n:03}').exists():n+=1
b=builds/f'v{n:03}';b.mkdir();write(b/'plan.json',p)
run('node',R/'scripts/generate.js',b/'plan.json',b/'deck.pptx');lint(b,p)
run(sys.executable,R/'scripts/render.py',b/'deck.pptx',b/'preview')
images=sorted((b/'preview').glob('slide-*.png'))
if len(images)!=len(p['slides']):raise SystemExit('Render count mismatch')
files=[b/'deck.pptx',b/'plan.json',b/'qa.json',b/'content-qa.json',*images]
write(b/'manifest.json',{'status':'awaiting-review','slides':len(images),'policy':policy(),'hashes':{str(f.relative_to(b)):digest(f) for f in files}})
print(b)
