import re
from PIL import Image, ImageDraw
def rects(path):
    out=[]
    for m in re.finditer(r'<rect x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)" fill="(#[0-9a-fA-F]+)"(?: opacity="([0-9.]+)")?',open(path).read()):
        x,y,w,h=map(int,m.group(1,2,3,4)); c=m.group(5); op=float(m.group(6) or 1)
        out.append((x,y,w,h,c,op))
    return out
ALL={m:rects(f'/tmp/ep/m-{m}.svg') for m in ['sourire','clin-doeil','heureux','surpris','endormi']}
BODY=ALL['sourire'][:40]
FACE={m:r[40:] for m,r in ALL.items()}
K='#1b1b1b'; W='#ffffff'; P='#ff9bbf'; S='#7fd3ff'
def R(x,y,w,h,c=K,op=1): return (x,y,w,h,c,op)
FACE['panique']=FACE['surpris'][:4]+[R(130,130,60,10),R(120,140,10,10),R(140,140,10,10),R(160,140,10,10),R(180,140,10,10),R(190,140,10,10)][:1]+[R(120,140,80,10),R(120,140,10,10)]
FACE['panique']=FACE['surpris'][:4]+[R(130,130,10,10),R(140,140,10,10),R(150,130,10,10),R(160,140,10,10),R(170,130,10,10),R(180,140,10,10)]
FACE['triste']=[R(100,100,20,20),R(100,100,10,10,W),R(200,100,20,20),R(200,100,10,10,W),R(90,90,30,10),R(200,90,30,10),R(80,130,20,10,P),R(220,130,20,10,P),R(130,140,60,10),R(120,150,10,10),R(190,150,10,10)]
FACE['mefiant']=[R(100,95,20,15),R(90,90,40,10),R(200,95,20,15),R(190,90,40,10),R(140,135,50,10)]
FACE['rire']=FACE['heureux']
FACE['off']=[]
SWEAT=[R(300,20,10,20,S),R(290,40,20,10,S),R(10,40,10,20,S),R(0,60,20,10,S)]
def screen_off(): return [R(60,50,200,120,'#10203a')]
def loading(p): 
    n=int(16*p)
    return [R(60,50,200,120,'#3f8ae6'),R(80,100,160,30,K),R(90,110,140,10,'#14321c')]+([R(90,110,int(140*p)//10*10,10,'#3ddc62')] if p>0 else [])
def draw(rs,U,img=None,ox=0,oy=0,size=(330,330)):
    if img is None: img=Image.new('RGBA',(int(size[0]*U),int(size[1]*U)),(0,0,0,0))
    d=ImageDraw.Draw(img,'RGBA')
    for x,y,w,h,c,op in rs:
        col=tuple(int(c[i:i+2],16) for i in (1,3,5))+(int(255*op),)
        d.rectangle([round((x+ox)*U),round((y+oy)*U),round((x+ox+w)*U)-1,round((y+oy+h)*U)-1],fill=col)
    return img
def pc(face='sourire',U=2.0,extra=(),sweat=False):
    rs=list(BODY)
    if face=='off': rs+=screen_off()
    elif isinstance(face,tuple) and face[0]=='load': rs+=loading(face[1])
    else: rs+=FACE[face]
    rs+=list(extra)
    if sweat: rs+=SWEAT
    return draw(rs,U,ox=5,oy=5)
# --- phone: 140 x 250 units grid of 10
PB='#2b2f36'; PS='#141b2e'; PH='#3d434d'
def phone(face='smug',U=2.0,screen=None,battery=None,dim=1.0):
    rs=[R(10,0,120,240),R(20,10,100,220,PB),R(20,10,100,10,PH),R(30,30,80,170,PS),R(60,15,20,5,'#0a0a0a'),R(55,210,30,10,'#0a0a0a'),
        # legs and feet
        R(40,240,10,20),R(90,240,10,20),R(30,255,25,10),R(85,255,25,10)]
    fc='#e8f4ff'
    if dim<1: fc='#%02x%02x%02x'%tuple(int(v*dim+20*(1-dim)) for v in (232,244,255))
    F={
     'smug':[R(45,80,20,10,fc),R(85,80,20,10,fc),R(40,72,25,8,PB),R(85,72,25,8,PB),R(55,120,40,10,fc),R(95,110,10,10,fc)],
     'parle':[R(45,75,15,20,fc),R(90,75,15,20,fc),R(60,115,30,20,fc),R(65,120,20,10,PS)],
     'rire':[R(40,85,10,10,fc),R(50,75,10,10,fc),R(60,85,10,10,fc),R(80,85,10,10,fc),R(90,75,10,10,fc),R(100,85,10,10,fc),R(50,110,50,20,fc),R(60,115,30,10,'#ff6f91')],
     'choque':[R(45,70,20,25,fc),R(85,70,20,25,fc),R(50,75,10,10,PS),R(90,75,10,10,PS),R(65,115,20,25,fc),R(70,120,10,15,PS)],
     'dort':[R(45,90,20,5,fc),R(85,90,20,5,fc),R(65,125,20,5,fc)],
     'off':[],
    }
    rs+=F[face]
    if screen=='apps':
        cols=['#ff5f8f','#ffb03a','#3fe0c0','#b56cff','#4a9be8','#3ddc62','#ffd23f','#ff7a5a','#7fe9ff']
        for i in range(9): rs.append(R(38+(i%3)*25,40+(i//3)*25,18,18,cols[i]))
    if battery is not None:
        rs+=[R(45,155,50,25,'#e8f4ff'),R(95,162,6,11,'#e8f4ff'),R(50,160,40,15,PS),R(50,160,max(4,int(40*battery)),15,'#ff3b3b')]
    return draw(rs,U,ox=5,oy=5,size=(150,275))
