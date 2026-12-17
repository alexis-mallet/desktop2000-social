import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_fc={}
def font(sz):
    if sz not in _fc: _fc[sz]=ImageFont.truetype(FONT,sz)
    return _fc[sz]
def wrap(d,text,f,maxw):
    lines=[];
    for para in text.split('\n'):
        cur=''
        for w in para.split(' '):
            t=(cur+' '+w).strip()
            if d.textlength(t.replace('*',''),font=f)<=maxw: cur=t
            else: lines.append(cur); cur=w
        lines.append(cur)
    return lines
def pill(img, text, y, sz=64, maxw=900, bg=(255,255,255), fg=(17,17,17), hl=(226,92,48), anchor='top', alpha=1.0, scale=1.0):
    """text with *highlight* words. draws centered multi-line pill block at y"""
    if alpha<=0: return
    sz=int(sz*scale); f=font(sz)
    d=ImageDraw.Draw(img)
    lines=wrap(d,text,f,maxw)
    lh=int(sz*1.18); padx=int(sz*0.42); pady=int(sz*0.22)
    hgt=len(lines)*lh
    y0 = y if anchor=='top' else (y-hgt//2 if anchor=='center' else y-hgt)
    layer=Image.new('RGBA',img.size,(0,0,0,0)); ld=ImageDraw.Draw(layer)
    for i,l in enumerate(lines):
        tw=d.textlength(l.replace('*',''),font=f)
        x0=(W-tw)/2; yy=y0+i*lh
        ld.rounded_rectangle([x0-padx,yy-pady+2,x0+tw+padx,yy+lh-pady+int(sz*0.12)],radius=int(sz*0.28),fill=bg+(int(255*alpha),))
    for i,l in enumerate(lines):
        tw=d.textlength(l.replace('*',''),font=f); x=(W-tw)/2; yy=y0+i*lh
        on=False
        for part in l.split('*'):
            if part:
                ld.text((x,yy),part,font=f,fill=(hl if on else fg)+(int(255*alpha),))
                x+=d.textlength(part,font=f)
            on=not on
    img.alpha_composite(layer) if img.mode=='RGBA' else img.paste(layer,(0,0),layer)
def big(img, text, y, sz=150, fg=(255,255,255), stroke=(0,0,0), sw=10, alpha=1.0, scale=1.0):
    if alpha<=0: return
    sz=int(sz*scale); f=font(sz); d=ImageDraw.Draw(img)
    layer=Image.new('RGBA',img.size,(0,0,0,0)); ld=ImageDraw.Draw(layer)
    tw=d.textlength(text,font=f)
    ld.text(((W-tw)/2,y-sz/2),text,font=f,fill=fg+(int(255*alpha),),stroke_width=sw,stroke_fill=stroke+(int(255*alpha),))
    img.paste(layer,(0,0),layer)
class Out:
    def __init__(self,path,fps=30):
        self.p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
        self.n=0
    def put(self,img):
        self.p.stdin.write(img.convert('RGB').tobytes()); self.n+=1
    def close(self):
        self.p.stdin.close(); self.p.wait()
def load(path): return Image.open(path).convert('RGB')
def music(video, out, track='/home/user/desktop2000-social/studio/music/chopin-valse-la-mineur.mp3', start=0, vol=1.0):
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',video]).decode())
    subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-ss',str(start),'-i',track,'-filter_complex',
      f'[1:a]atrim=0:{dur},afade=t=in:d=0.3,afade=t=out:st={max(0,dur-1.2)}:d=1.2,volume={vol},loudnorm=I=-14:TP=-1.5[a]',
      '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out],check=True)
