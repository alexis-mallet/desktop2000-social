import sys, math, random; sys.path.insert(0,'/tmp/ep'); sys.path.insert(0,'/tmp/ed')
import chars
from comp import Out, music
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30; W,H=1080,1920; DUR=26.0
BG=Image.open('/tmp/ep/wall_big.png').convert('RGB')   # 1404x2496
PIX='/tmp/ep/pix.ttf'
def fnt(s): return ImageFont.truetype(PIX,s)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def inout(t,a,b): return 0 if t<a else (1 if t>b else ease((t-a)/(b-a)))
cache={}
def sprite(key,fn):
    if key not in cache: cache[key]=fn()
    return cache[key]
def place(canvas,img,cx,by,scale=1.0,rot=0.0,sx=1.0,sy=1.0,alpha=1.0):
    w,h=img.size; nw,nh=max(1,int(w*scale*sx)),max(1,int(h*scale*sy))
    im=img.resize((nw,nh),Image.NEAREST)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1: a=im.split()[3].point(lambda v:int(v*alpha)); im.putalpha(a)
    canvas.alpha_composite(im,(int(cx-im.size[0]/2),int(by-im.size[1]+ (im.size[1]-nh)/2 if rot else by-nh)))
def shadow(canvas,cx,by,w,op=0.25):
    sh=Image.new('RGBA',canvas.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.ellipse([cx-w/2,by-w*0.06,cx+w/2,by+w*0.06],fill=(20,60,10,int(255*op)))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
def bubble(canvas,text,x,y,tail_x,tail_y,sz=64,maxw=820,t=1.0):
    if t<=0: return
    f=fnt(sz); d=ImageDraw.Draw(canvas)
    words=text.split(' '); lines=[]; cur=''
    for w_ in words:
        tt=(cur+' '+w_).strip()
        if d.textlength(tt,font=f)<=maxw: cur=tt
        else: lines.append(cur); cur=w_
    lines.append(cur)
    lh=int(sz*1.15); tw=max(d.textlength(l,font=f) for l in lines); bw=tw+70; bh=len(lines)*lh+44
    s=0.6+0.4*ease(t*1.6)
    layer=Image.new('RGBA',(int(bw+40),int(bh+120)),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    ox,oy=20,20
    tx=min(max(tail_x-(x-bw/2),40),bw-40)
    ld.rounded_rectangle([ox,oy,ox+bw,oy+bh],radius=26,fill=(255,255,255,255),outline=(27,27,27,255),width=7)
    poly=[(ox+tx-26,oy+bh-4),(ox+tx+26,oy+bh-4),(ox+tx+(14 if tail_x>x else -14),oy+bh+60)]
    ld.polygon(poly,fill=(255,255,255,255),outline=(27,27,27,255)); ld.line([poly[0],poly[2],poly[1]],fill=(27,27,27,255),width=7)
    ld.rectangle([ox+tx-20,oy+bh-8,ox+tx+20,oy+bh-1],fill=(255,255,255,255))
    for i,l in enumerate(lines):
        lw=ld.textlength(l,font=f); ld.text((ox+(bw-lw)/2,oy+22+i*lh),l,font=f,fill=(27,27,27,255))
    layer=layer.resize((int(layer.size[0]*s),int(layer.size[1]*s)),Image.BICUBIC)
    canvas.alpha_composite(layer,(int(x-layer.size[0]/2),int(y-layer.size[1]*(bh+20)/(bh+120))))
def title(canvas,t):
    if t>2.6: return
    a=1-inout(t,2.0,2.6); d=ImageDraw.Draw(canvas)
    for txt,sz,yy in (('DESKTOP 2000',96,150),('Épisode 2 : Le rival',58,270)):
        f=fnt(sz); tw=d.textlength(txt,font=f)
        lay=Image.new('RGBA',canvas.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
        ld.text(((W-tw)/2,yy),txt,font=f,fill=(255,255,255,int(255*a)),stroke_width=8,stroke_fill=(27,60,140,int(255*a)))
        canvas.alpha_composite(lay)
GROUND=1480
def frame(t):
    # camera
    zoom=1.0+0.18*inout(t,8.6,9.4)-0.18*inout(t,11.0,11.8)+0.22*inout(t,19.0,19.8)-0.22*inout(t,23.0,23.6)
    camx=540-120*inout(t,8.6,9.4)+120*inout(t,11.0,11.8)-120*inout(t,19.0,19.8)+120*inout(t,23.0,23.6)
    camy=0
    cw,ch=1404/zoom*W/1404*1.3/1.3,0
    # world canvas = 1404x2496 mapped later; draw on world at 1.3 scale
    world=BG.copy().convert('RGBA')
    S=1.3; WX=lambda x:(x-540)*S+702
    # --- phone motion
    land=0.95
    if t<land: py=lerp(-300,GROUND,ease(t/land)**2); psq=(1,1)
    else:
        k=t-land; py=GROUND-abs(math.sin(k*9))*60*math.exp(-k*6); psq=(1+0.25*math.exp(-k*10),1-0.25*math.exp(-k*10))
    px=820; prot=0
    pface='smug'; pscreen=None; pbat=None; pdim=1.0
    if 2.0<t<3.6 or 4.8<t<7.6: pface='parle' if int(t*7)%2 else 'smug'
    if 5.6<t<7.8: pscreen='apps'; pface='off'
    if 10.6<t<13.4:
        pface='rire'; px+=math.sin(t*60)*6; 
    if 13.4<t<17.0: pface='choque'; pbat=1 if int(t*4)%2 else 0.05
    if 15.2<t<16.8: pface='parle' if int(t*7)%2 else 'choque'
    if t>=16.8: pdim=max(0.0,1-(t-16.8)/0.8); pface='dort' if pdim>0.2 else 'off'
    if t>17.8: prot=-90*ease((t-17.8)/0.45); px+=60*ease((t-17.8)/0.45); 
    # --- pc motion
    pcx=300; pcy=GROUND; pface_pc='heureux'; sq=(1,1); sweat=False; pcs=1.0
    pcy-=abs(math.sin(t*5))*18 if t<0.95 else 0
    if 0.95<t<1.5: pface_pc='surpris'; k=t-0.95; pcy-=math.sin(min(1,k/0.4)*math.pi)*90
    elif 1.5<t<4.2: pface_pc='surpris' if t<2.4 else 'mefiant'
    elif 4.2<t<8.4: pface_pc='mefiant' if t<6.0 else 'panique'; sweat=t>6.0; pcs=1-0.06*inout(t,6,7.5)
    elif 8.4<t<10.6: pface_pc='panique'; sweat=True; pcs=0.94
    elif 10.6<t<13.6: pface_pc='triste'; pcs=0.94-0.04*inout(t,10.6,11.2)
    elif 13.6<t<18.6: pface_pc='surpris' if t<16 else 'mefiant'; pcs=0.9+0.1*inout(t,14,15)
    elif 18.6<t<22.6: pface_pc='clin-doeil' if t>19.2 else 'sourire'
    elif t>=22.6: pface_pc='heureux'; pcy-=abs(math.sin((t-22.6)*7))*40
    if int(t*10)%37==0 and pface_pc in ('sourire','mefiant'): pface_pc='endormi'  # blink
    breath=1+0.012*math.sin(t*3)
    # draw: shadows + chars (y mapped)
    shadow(world,WX(pcx),GROUND*S+150,600*pcs)
    pcimg=sprite(('pc',pface_pc if isinstance(pface_pc,str) else str(pface_pc),sweat),lambda:chars.pc(pface_pc,U=2.0,sweat=sweat))
    place(world,pcimg,WX(pcx),pcy*S+150*1.0+ (0),scale=pcs*S*1.0,sx=sq[0]*breath,sy=sq[1]/breath)
    if t>0.2:
        shadow(world,WX(px),GROUND*S+150,380*(0.4+0.6*min(1,max(0,(py+300)/(GROUND+300)))),0.22)
    phimg=sprite(('ph',pface,pscreen,pbat,round(pdim,2)),lambda:chars.phone(pface,U=2.0,screen=pscreen,battery=pbat,dim=pdim))
    place(world,phimg,WX(px),py*S+150,scale=S*1.15,rot=prot,sx=psq[0],sy=psq[1])
    # crop camera
    vw,vh=1080*1.3/zoom*(1/1.0),1920*1.3/zoom
    cx=WX(camx); cy=2496*0.60
    box=(int(cx-vw/2),int(cy-vh/2),int(cx+vw/2),int(cy+vh/2))
    box=(max(0,min(box[0],1404-int(vw))),max(0,min(box[1],2496-int(vh))),0,0)
    box=(box[0],box[1],box[0]+int(vw),box[1]+int(vh))
    out=world.crop(box).resize((W,H),Image.BICUBIC)
    # overlays in screen space
    title(out,t)
    # bubbles (screen coords approx)
    def sx_(wx): return (WX(wx)-box[0])*W/vw
    def sy_(wy): return (wy*S+150-box[1])*H/vh
    if 2.0<t<3.8: bubble(out,'Salut, papy.',sx_(740),sy_(GROUND-640),sx_(830),sy_(GROUND-470),t=(t-2.0)*2)
    if 4.6<t<8.2: bubble(out,'Moi j’ai 200 applis, la 4K et la 5G.',560,sy_(GROUND-700),sx_(830),sy_(GROUND-470),t=(t-4.6)*2)
    if 8.8<t<10.8: bubble(out,'…moi j’ai le Démineur.',sx_(330),sy_(GROUND-700),sx_(330),sy_(GROUND-560),t=(t-8.8)*2)
    if 10.8<t<13.3: bubble(out,'HAHAHA',sx_(830),sy_(GROUND-650),sx_(830),sy_(GROUND-470),sz=70,t=(t-10.8)*2)
    if 14.4<t<16.8: bubble(out,'Attends… 1 % ?!',sx_(740),sy_(GROUND-650),sx_(830),sy_(GROUND-470),t=(t-14.4)*2)
    if 19.6<t<22.8: bubble(out,'Moi, je suis branché sur le secteur.',sx_(380),sy_(GROUND-720),sx_(330),sy_(GROUND-560),t=(t-19.6)*2)
    if t>23.4:
        d=ImageDraw.Draw(out); a=inout(t,23.4,23.9)
        for txt,sz,yy in (('Épisode 3 : la coupure de courant',52,200),('À suivre…',64,290)):
            f=fnt(sz); tw=d.textlength(txt,font=f)
            lay=Image.new('RGBA',out.size,(0,0,0,0)); ImageDraw.Draw(lay).text(((W-tw)/2,yy),txt,font=f,fill=(255,255,255,int(255*a)),stroke_width=7,stroke_fill=(27,60,140,int(255*a)))
            out.alpha_composite(lay)
    return out
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='stills':
        for t in [0.5,1.2,2.8,6.5,9.6,12,15,17.4,18.4,21,24.5]: frame(t).convert('RGB').resize((270,480)).save(f'/tmp/ep/st_{t}.png')
    else:
        o=Out('/tmp/ep/ep2_v.mp4')
        for i in range(int(DUR*FPS)): o.put(frame(i/FPS))
        o.close(); music('/tmp/ep/ep2_v.mp4','/tmp/ep/ep2.mp4'); print('ok')
