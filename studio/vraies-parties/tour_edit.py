import sys, json; sys.path.insert(0,'/tmp/ed')
from comp import *
D='/tmp/rec/tour'; ns=json.load(open('/tmp/rec/tour_n.json'))
n_of=lambda f: ns[f-20] if f>=20 else 0
NF=20+len(ns)
BG=(20,137,157)
SC=0.87; CW,CH=int(1080*SC),int(1860*SC); DY=1920-CH; DX=(1080-CW)//2
def fr(i):
    im=load(f'{D}/f{i:06d}.jpg').crop((0,0,1080,1860)).resize((CW,CH),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(DX,DY)); return out
first=lambda pred: next(f for f in range(20,NF) if pred(n_of(f)))
f_over=first(lambda n:n>=1000); f95=first(lambda n:n>=95 and n<1000); f4=first(lambda n:n>=4)
print('over',f_over,'f95',f95,'f4',f4,'NF',NF)
seq=[]
# A: 2x from frame 22 until n>=4
f=22
while f<f4: seq.append((f,'hook')); f+=2
# B: timelapse n 4->95 in 7.5s (225 frames), linear in floors with fractional frames
fl=[first(lambda n,k=k:n>=k and n<1000) for k in range(4,96)]
for j in range(225):
    x=4+91*(j/225); k=int(x)-4; a=fl[k]; b=fl[min(k+1,len(fl)-1)]
    seq.append((int(a+(b-a)*(x-int(x))),'hook'))
# C: real time 95 -> over + 45 frames
for f in range(f95,min(NF,f_over+50)):
    rep = 3 if f_over-6 <= f < f_over+10 else 1
    for _ in range(rep): seq.append((f,'tension' if f<f_over else 'fail'))
o=Out('/tmp/ed/tour_v.mp4')
nfail=0
for idx,(f,tag) in enumerate(seq):
    out=fr(f); n=n_of(f)%1000
    if tag=='hook': pill(out,'100 étages.\n*Zéro erreur ?*',60,sz=76)
    elif tag=='tension': pill(out,'Plus que *%d*…'%(100-n) if n<99 else '*Le dernier.*',90,sz=80)
    else:
        nfail+=1; pill(out,'NON.',90,sz=90,scale=min(1,0.6+nfail/8))
    o.put(out)
last=fr(seq[-1][0])
for k in range(55):
    out=last.copy(); pill(out,"À *un* étage.\nTon record à toi ?",50,sz=76); o.put(out)
o.close()
music('/tmp/ed/tour_v.mp4','/tmp/ed/tour.mp4')
print('ok',len(seq)+55)
