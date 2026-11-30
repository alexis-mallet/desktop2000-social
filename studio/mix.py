import json, sys, wave, numpy as np, random
import sfx
from sfx import place, SR
import render

def rd(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768

def mix(name):
    segs=json.load(open(f'seg{name}.json')); st=[s['st'] for s in segs]; en=[s['en'] for s in segs]
    end_t=segs[-1]['en']+0.25; dur=end_t+render.END_LEN
    n=int(dur*SR); vo=np.zeros(n); v=rd(f'vo{name}.wav'); vo[:min(n,len(v))]=v[:n]
    fx=np.zeros(n); mu=np.zeros(n)
    if name=='A':
        place(fx,sfx.screech(0.85),0,1.0)
        for k in range(8):
            t=0.95+k*0.45
            if t<st[2]-0.1: place(fx,sfx.v8_chirps(0.25)*(1 if k%2 else 0.7),t,0.35)
        place(fx,sfx.step_sfx(),st[2],0.5); place(fx,sfx.dtmf('0860123456'),st[2]+0.05,0.55)
        b2=en[2]+0.05; place(fx,sfx.step_sfx(),b2,0.4); place(fx,sfx.answer_tone(st[3]-b2+0.05),b2,0.85)
        place(fx,sfx.answer_tone(en[3]-st[3]),st[3],0.03)
        b3=en[3]+0.05; place(fx,sfx.step_sfx(),b3,0.4); place(fx,sfx.probing(st[4]-b3+0.05),b3,0.9)
        place(fx,sfx.probing(en[4]-st[4]),st[4],0.05)
        tr=sfx.training(st[5]-en[4]-0.12); place(fx,tr,en[4]+0.05,0.9)
        place(fx,sfx.ding()[:int(0.15*SR)]*np.linspace(1,0,int(0.15*SR)),en[5]+0.02,0.4)
        s_cut=st[6]-0.1; place(fx,sfx.boom(),s_cut-0.08,0.3); place(fx,sfx.training(0.08),s_cut-0.08,0.5)
        s_hang=st[7]-0.15; place(fx,sfx.click(),s_hang,0.9); place(fx,sfx.click(),s_hang+0.06,0.7); place(fx,sfx.whoosh(0.3),s_hang,0.5)
        place(mu,sfx.end_chord(60),end_t,1.0); place(fx,sfx.blip(1320,0.06),end_t,0.4)
    else:
        bed=sfx.chiptune(st[5]+0.1); bed*=np.linspace(1,1,len(bed)); bed[-int(0.1*SR):]*=np.linspace(1,0,int(0.1*SR))
        place(mu,bed,0,0.55)
        t=0.0
        while t<st[2]:
            place(fx,sfx.card_flick(),t+0.05,0.45); t+=0.42
        place(fx,sfx.step_sfx(),st[2],0.5)
        r=random.Random(2)
        for k in range(5): place(fx,sfx.click(),st[2]+0.4+k*0.5+r.uniform(0,0.15),0.5)
        place(fx,sfx.step_sfx(),st[3],0.5); place(fx,sfx.click(),st[3]+0.3,0.6); place(fx,sfx.whoosh(0.3),st[3]+0.4,0.35); place(fx,sfx.card_flick(),st[3]+1.3,0.7)
        place(fx,sfx.step_sfx(),st[4],0.5)
        for k in range(1,6): place(fx,sfx.click(),st[4]+0.2+k*0.35,0.5); place(fx,sfx.pop(),st[4]+0.2+k*0.35+0.01,0.5)
        place(fx,sfx.thump(),st[5],0.5)
        tense=sfx.tri(sfx.NOTE(33),st[7]-st[6])*0.3*sfx.env(int((st[7]-st[6])*SR),0.05,0.2)
        place(mu,tense,st[6],0.6)
        place(fx,sfx.boom(),st[6]+0.9,1.0); place(fx,sfx.thump(),st[6]+0.9,0.8)
        place(fx,sfx.whoosh(0.3),st[7]-0.05,0.5)
        place(mu,sfx.chiptune(end_t-st[7]+0.2,bpm=112),st[7],0.35)
        place(mu,sfx.end_chord(60),end_t,1.0)
    mu*=sfx.duck(vo,0.65)
    out=vo*1.0+mu*0.5+fx*0.8
    out=out/np.abs(out).max()*0.95
    w=wave.open(f'mix{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
    print(name,'audio',dur)
mix(sys.argv[1])
