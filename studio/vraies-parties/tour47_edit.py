import sys, json; sys.path.insert(0,'/tmp/ed')
from comp import *
D='/tmp/rec/tour'; ns=json.load(open('/tmp/rec/tour_n.json'))
n_of=lambda f: ns[f-20] if f>=20 else 0
NF=20+len(ns); BG=(20,137,157)
SC=0.87; CW,CH=int(1080*SC),int(1860*SC); DY=1920-CH; DX=(1080-CW)//2
def fr(i):
    im=load(f'{D}/f{i:06d}.jpg').crop((0,0,1080,1860)).resize((CW,CH),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(DX,DY)); return out
first=lambda pred: next(f for f in range(20,NF) if pred(n_of(f)))
f_over=first(lambda n:n>=1000); f3=first(lambda n:n>=3); f40=first(lambda n:n>=40 and n<1000)
seq=[]
f=22
while f<f3: seq.append((f,'hook')); f+=2
fl=[first(lambda n,k=k:n>=k and n<1000) for k in range(3,41)]
for j in range(180):
    x=3+37*(j/180); k=int(x)-3; a=fl[k]; b=fl[min(k+1,len(fl)-1)]
    seq.append((int(a+(b-a)*(x-int(x))),'build'))
for f in range(f40,min(NF,f_over+50)):
    rep = 3 if f_over-6 <= f < f_over+10 else 1
    for _ in range(rep): seq.append((f,'tension' if f<f_over else 'fail'))
o=Out('/tmp/ed/tour47_v.mp4'); nfail=0
for i,(f,tag) in enumerate(seq):
    out=fr(f); n=n_of(f)%1000
    if tag in('hook','build') and i<75: pill(out,'Mets *pause* quand\ntu crois qu’il rate.',60,sz=70)
    elif tag=='build': pill(out,'*%d*'%n,90,sz=96)
    elif tag=='tension': pill(out,'*%d*'%n,90,sz=96)
    else:
        nfail+=1; pill(out,'*%d.* T’avais mis pause où ?'%(n),90,sz=70,scale=min(1,0.6+nfail/8))
    o.put(out)
last=fr(seq[-1][0]); n=n_of(seq[-1][0])%1000
for k in range(55):
    out=last.copy(); pill(out,'Raté au *%d*.\nT’avais mis pause où ?'%(n+1),50,sz=72); o.put(out)
o.close()
music('/tmp/ed/tour47_v.mp4','/tmp/ed/tour47.mp4',track='/home/user/desktop2000-social/studio/music/chopin-prelude-7.mp3')
print('ok',(len(seq)+55)/30,'s')
