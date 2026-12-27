# usage: sheet.sh "t1,t2,.." out.jpg : 9 stills on one page
rm -rf st; mkdir st; node go.mjs stills "$1" x st ${3:-8130} | grep -v "LOG \|ms$"
python3 - "$2" <<'P'
from PIL import Image
import glob,sys
f=sorted(glob.glob('st/*.jpg'),key=lambda p:float(p[3:-4]))
S=Image.new('RGB',(1920,1080))
for i,p in enumerate(f[:9]):S.paste(Image.open(p).resize((640,360)),((i%3)*640,i//3*360))
S.save(sys.argv[1])
P
