import sys; sys.path.insert(0,'/tmp/ed')
from comp import *
BG=(20,137,157)
SC=0.87; CW,CH=int(1080*SC),int(1860*SC); DY=1920-CH; DX=(1080-CW)//2
srcs=['/tmp/d2k/g%02d.jpg'%i for i in [0,1,2,3,4,5,10,11]]+['/tmp/rec/flip/f000200.jpg']
imgs=[load(s).crop((0,0,1080,1860)) for s in srcs]
def fr(im,z=1.0):
    if z!=1.0:
        w,h=im.size; cw,ch=int(w/z),int(h/z); im=im.crop(((w-cw)//2,(h-ch)//2,(w+cw)//2,(h+ch)//2))
    im=im.resize((CW,CH),Image.BILINEAR)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(DX,DY)); return out
o=Out('/tmp/ed/age_v.mp4')
for k in range(42):
    out=fr(imgs[0]); pill(out,"Eux : « T'as quel âge ? »",70,sz=68); o.put(out)
for j,im in enumerate(imgs):
    for k in range(15):
        out=fr(im,1.0+0.05*k/15); pill(out,"Eux : « T'as quel âge ? »\n*Moi :*",70,sz=68); o.put(out)
for k in range(50):
    out=fr(imgs[-1],1.05); pill(out,"Le tien, c'était lequel ?",70,sz=68); o.put(out)
o.close()
music('/tmp/ed/age_v.mp4','/tmp/ed/D2_tas-quel-age.mp4',track='/home/user/desktop2000-social/studio/music/chopin-valse-la-mineur.mp3',start=20)
