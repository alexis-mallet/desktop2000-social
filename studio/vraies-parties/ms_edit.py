import sys; sys.path.insert(0,'/tmp/ed')
from comp import *
src=sys.argv[1] if len(sys.argv)>1 else 'boom'
D=f'/tmp/rec/ms_{src}'
F=lambda i: f'{D}/f{i:06d}.jpg'
BG=(20,137,157)
# full crop: title+board y 0..1320 at dest y 300
CROP=(0,0,1080,1320); DY=300
ZC=(988,330)  # center between the two cells (px)
def frame(i, z=0.0):
    im=load(F(i))
    # zoom: interpolate crop box toward box around ZC with scale 2.4
    s=1+1.2*z
    cw,ch=1080/s,1320/s
    cx=540+(ZC[0]-540)*z; cy=660+(ZC[1]-660)*z
    x0=min(max(0,cx-cw/2),1080-cw); y0=min(max(250*z,cy-ch/2),1320-ch)
    c=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((1080,1320),Image.LANCZOS)
    out=Image.new('RGB',(W,H),BG); out.paste(c,(0,DY))
    return out,(x0,y0,s)
def label(out,geo,cellx,txt,col):
    x0,y0,s=geo
    # cell centers px: A 14 at x=956,y=307 ; B 15 at 1020
    X=(cellx-x0)*s; Y=(307-y0)*s+DY
    d=ImageDraw.Draw(out); f=font(int(60))
    r=int(32*s/2+14)
    d.rounded_rectangle([X-r,Y-r,X+r,Y+r],radius=12,outline=col,width=8)
    tw=d.textlength(txt,font=f); d.text((X-tw/2,Y-r-78),txt,font=f,fill=col,stroke_width=6,stroke_fill=(0,0,0))
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
o=Out(f'/tmp/ed/ms_{src}_v.mp4')
HOOK='*39 mines* trouvées.\nIl en reste une.'
# 1) solving 15..135
for i in range(15,136):
    out,_=frame(i); pill(out,HOOK,60,sz=72); o.put(out)
# 2) hold+zoom, 80 frames using idle frames 140..
for k in range(80):
    z=ease(k/20)
    out,g=frame(140+k,z)
    pill(out,'Une mine. Deux cases.\n*A ou B ?*',70,sz=66)
    if k>=22:
        label(out,g,956,'A',(255,214,64)); label(out,g,1020,'B',(255,214,64))
    o.put(out)
# 3) click
for k in range(90):
    if k<24:
        out,g=frame(225,1); label(out,g,956,'A',(255,214,64)); label(out,g,1020,'B',(255,214,64)); pill(out,'Je clique sur… *B*',70,sz=66)
    else:
        j=k-24; z=1-ease((j-20)/15) if j>20 else 1
        out,g=frame(min(315,226+j),z); pill(out,'Évidemment.',70,sz=66)
    o.put(out)
# 4) end card
for k in range(60):
    out,_=frame(315)
    pill(out,"T'aurais cliqué où ?",95,sz=66)
    o.put(out)
o.close()
music(f'/tmp/ed/ms_{src}_v.mp4', f'/tmp/ed/ms_{src}.mp4', track='/home/user/desktop2000-social/studio/music/chopin-prelude-7.mp3')
print('ok')
