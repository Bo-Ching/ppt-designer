import sys,subprocess,tempfile,shutil
from pathlib import Path
import fitz
from PIL import Image,ImageOps,ImageDraw
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
lo=shutil.which('libreoffice') or shutil.which('soffice');assert lo,'Install LibreOffice and add it to PATH'
with tempfile.TemporaryDirectory() as d:
 subprocess.run([lo,'-env:UserInstallation='+Path(d,'profile').as_uri(),'--headless','--convert-to','pdf','--outdir',d,str(src)],check=True,timeout=180)
 pdf=Path(d,src.stem+'.pdf');assert pdf.exists(),'Render failed';doc=fitz.open(pdf);thumbs=[]
 for i,page in enumerate(doc,1):
  f=out/f'slide-{i:03}.png';page.get_pixmap(matrix=fitz.Matrix(1.6,1.6),alpha=False).save(f);im=Image.open(f).convert('RGB');im.thumbnail((320,180));thumbs.append(im.copy())
 for start in range(0,len(thumbs),24):
  batch=thumbs[start:start+24];sheet=Image.new('RGB',(4*340,((len(batch)+3)//4)*210),'#eeeeee');draw=ImageDraw.Draw(sheet)
  for j,im in enumerate(batch):x=j%4*340+10;y=j//4*210+8;sheet.paste(im,(x,y));draw.text((x,y+182),str(start+j+1),fill='black')
  sheet.save(out/('contact-sheet.png' if start==0 else f'contact-sheet-{start//24+1}.png'))
