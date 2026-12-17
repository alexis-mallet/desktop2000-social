import sys; sys.path.insert(0,'/tmp/ed')
from comp import *
D='/tmp/rec/tortue'; BG=(14,60,110)
SC=0.87; CW,CH=int(1080*SC),int(1860*SC); DY=1920-CH; DX=(1080-CW)//2
def fr(i):
    im=load(f'{D}/f{i:06d}.jpg').crop((0,0,1080,1860)).resize((CW,CH),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(DX,DY)); return out
seq=list(range(16,61))+list(range(61,1340,4))+list(range(1340,1400))+[1400]*10+list(range(1400,1430))
Z=[(0,'Récif corallien'),(465,'Forêt d’algues'),(820,'Épave engloutie'),(1095,'Fosse volcanique'),(1347,'Abysses')]
o=Out('/tmp/ed/tortue_v.mp4')
for j,f in enumerate(seq):
    out=fr(f)
    if j<110: pill(out,'*1000 m.*\nPresque personne n’y arrive.',50,sz=72)
    elif f<1370:
        name=[n for s,n in Z if f>=s][-1]
        m='0' if f<465 else ('250 m' if f<820 else ('500 m' if f<1095 else ('750 m' if f<1347 else '1000 m')))
        pill(out,name,60,sz=70); pill(out,'*'+m+'*' if f>=465 else 'Départ',165,sz=56,bg=(17,17,17),fg=(255,255,255),hl=(255,214,64))
    else:
        pill(out,'*1022 m.*\nEt toi, tu vas jusqu’où ?',50,sz=74)
    o.put(out)
o.close()
music('/tmp/ed/tortue_v.mp4','/tmp/ed/tortue.mp4',track='/home/user/desktop2000-social/studio/music/chopin-prelude-7.mp3')
print('ok',len(seq))
