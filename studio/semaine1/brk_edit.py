import sys; sys.path.insert(0,'/tmp/ed')
from comp import *
D='/tmp/rec/brk'; BG=(20,137,157)
SC=0.87; CW,CH=int(1080*SC),int(1860*SC); DY=1920-CH; DX=(1080-CW)//2
def fr(i):
    im=load(f'{D}/f{i:06d}.jpg').crop((0,0,1080,1860)).resize((CW,CH),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(DX,DY)); return out
o=Out('/tmp/ed/brk_v.mp4')
for i in range(30,480):
    out=fr(i); pill(out,"POV : on est en 2005, mercredi 14 h.\n*Le PC familial est enfin libre.*",50,sz=54); o.put(out)
for i in range(480,595):
    out=fr(i); pill(out,"…jusqu'à ce que\n*ta sœur rentre.*",50,sz=62); o.put(out)
o.close()
music('/tmp/ed/brk_v.mp4','/tmp/ed/D3_pov-mercredi-2005.mp4',track='/home/user/desktop2000-social/studio/music/chopin-prelude-7.mp3')
