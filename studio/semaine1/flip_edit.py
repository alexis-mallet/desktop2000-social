import sys; sys.path.insert(0,'/tmp/ed')
from comp import *
D='/tmp/rec/flip'; BG=(20,137,157)
SC=0.87; CW,CH=int(1080*SC),int(1860*SC); DY=1920-CH; DX=(1080-CW)//2
def fr(i):
    im=load(f'{D}/f{i:06d}.jpg').crop((0,0,1080,1860)).resize((CW,CH),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(DX,DY)); return out
o=Out('/tmp/ed/flip_v.mp4')
for i in range(20,470):
    out=fr(i); pill(out,"Si tu reconnais ce flipper,\n*t'as grandi avec le PC familial.*",50,sz=58); o.put(out)
for i in range(470,545):
    out=fr(i); pill(out,"Ton record, à l'époque ?\n*Dis-le en commentaire.*",50,sz=58); o.put(out)
o.close()
music('/tmp/ed/flip_v.mp4','/tmp/ed/D1_flipper.mp4')
