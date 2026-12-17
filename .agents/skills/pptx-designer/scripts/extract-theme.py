import sys,json,collections
from pptx import Presentation
p=Presentation(sys.argv[1]);colors=collections.Counter();fonts=collections.Counter();sizes=collections.Counter()
for s in p.slides:
 colors.update(s._element.xpath('.//a:srgbClr/@val'));fonts.update(s._element.xpath('.//a:latin/@typeface'));sizes.update(s._element.xpath('.//a:rPr/@sz | .//a:defRPr/@sz'))
print(json.dumps({'width':p.slide_width/914400,'height':p.slide_height/914400,'explicitColors':colors,'explicitFonts':fonts,'fontSizesHundredthsPt':sizes,'note':'Explicit styles only; inspect rendered reference and theme/master separately.'},indent=2,ensure_ascii=False))
