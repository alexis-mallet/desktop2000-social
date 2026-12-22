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
f_over=first(lambda n:n>=1000); f4=first(lambda n:n>=4); f290=first(lambda n:n>=290 and n<1000)
seq=[]
f=22
while f<f4: seq.append((f,'hook')); f+=2
fl=[first(lambda n,k=k:n>=k and n<1000) for k in range(4,291)]
for j in range(330):
    x=4+286*(j/330)**1.15; k=min(int(x)-4,len(fl)-2); a=fl[k]; b=fl[k+1]
    seq.append((int(a+(b-a)*(x-int(x))),'build'))
for f in range(f290,min(NF,f_over+45)):
    rep = 3 if f_over-6 <= f < f_over+8 else 1
    for _ in range(rep): seq.append((f,'tension' if f<f_over else 'end'))
o=Out('/tmp/ed/tour300_v.mp4')
for i,(f,tag) in enumerate(seq):
    out=fr(f); n=n_of(f)%1000
    if i<70: pill(out,'Chaque étage est un peu\nplus *étroit*. Jusqu’où ?',60,sz=70)
    elif tag in('build','tension'): pill(out,'*%d*'%n,90,sz=96)
    else: pill(out,'*300.*',90,sz=110)
    o.put(out)
last=fr(seq[-1][0])
for k in range(55):
    out=last.copy(); pill(out,'*300 étages* sur 1 cube.\nTu serais allé jusqu’où ?',50,sz=72); o.put(out)
o.close()
music('/tmp/ed/tour300_v.mp4','/tmp/ed/tour300.mp4')
print('ok',(len(seq)+55)/30,'s')
