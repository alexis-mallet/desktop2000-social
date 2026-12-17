import sys, os; sys.path.insert(0,'/tmp/ed')
from comp import *
D='/tmp/rec/snake'; BG=(20,137,157)
NF=len([f for f in os.listdir(D) if f.endswith('.jpg')])
CR=(160,330,920,1430); s=1080/(CR[2]-CR[0]); CH=int((CR[3]-CR[1])*s); DY=1920-CH
def fr(i):
    im=load(f'{D}/f{i:06d}.jpg').crop(CR).resize((1080,CH),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(im,(0,DY)); return out
TAIL=int(sys.argv[1]); RT=int(sys.argv[2]); END=int(sys.argv[3])   # TAIL = first frame of the dense end part
seq=list(range(12,72))
mid=list(range(72,TAIL)); k=330/len(mid); seq+= [mid[int(j/k)] for j in range(330)] if len(mid)>330 else mid
tail=list(range(TAIL,RT)); st=max(1,len(tail)//90); seq+=tail[::st]
seq+=list(range(RT,END+1))+[END]*70
o=Out('/tmp/ed/snake_v.mp4')
for j,f in enumerate(seq):
    out=fr(f)
    if j<95: pill(out,'Personne n’a jamais\nfini *Snake*.',60,sz=78)
    elif j<len(seq)-75: pill(out,'Le serpent grandit…',70,sz=66) if j<len(seq)-140 else pill(out,'Plus que *quelques cases*…',70,sz=66)
    else: pill(out,'*Tout l’écran.*\nEt ton record à toi ?',50,sz=76)
    o.put(out)
o.close()
music('/tmp/ed/snake_v.mp4','/tmp/ed/snake.mp4')
print('ok',len(seq),NF)
