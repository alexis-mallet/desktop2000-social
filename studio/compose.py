"""Monte un reel à partir d'extraits de jeu filmés (dossiers de JPG 1080x1920) + textes + son."""
import json, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
import pix, sfx
from sfx import SR, place
from trials import text_box, F, YEL, NAVY

FPS = 30

SND = {
    'launch': lambda: sfx.whoosh(0.25) * 0.9,
    'boom': lambda: sfx.boom() * 1.1,
    'bounce': lambda: sfx.blip(330, 0.06),
    'hit': lambda: sfx.thump() * 0.8,
    'point': lambda: sfx.ding() * 0.6,
    'flip': lambda: sfx.pop(),
    'click': lambda: sfx.click() * 0.6,
    'win': lambda: sfx.ding(),
    'lose': lambda: sfx.blip(220, 0.3),
}


def tag(big, text, y=1700):
    """petite signature en bas : nom du jeu."""
    d = ImageDraw.Draw(big)
    f = F(40)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([540 - w / 2 - 28, y - 36, 540 + w / 2 + 28, y + 36], 36, fill=NAVY)
    d.text((540, y), text, fill=(255, 255, 255), font=f, anchor='mm')


def build(name, segs, overlays, dur_tail=0.0, music=None, extra_sfx=(), log_sfx=True):
    """segs: [(dossier, frame_debut, nb_frames)] ; overlays: [(t0, t1, fn(big, lt))]"""
    frames = []
    events = []
    t = 0
    for (d, s0, n) in segs:
        log = []
        if log_sfx and os.path.exists(f'{d}/sfx.json'):
            log = json.load(open(f'{d}/sfx.json'))
        for k, nm in log:
            if s0 <= k < s0 + n:
                events.append((t + (k - s0) / FPS, nm))
        for i in range(n):
            frames.append(f'{d}/f{s0 + i:04d}.jpg')
        events.append((t, '_cut'))
        t += n / FPS
    dur = len(frames) / FPS
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                          f'gv_{name}.mp4'], stdin=subprocess.PIPE)
    for i, f in enumerate(frames):
        big = Image.open(f).convert('RGB')
        tt = i / FPS
        for (a, b, fn) in overlays:
            if a <= tt < b:
                fn(big, tt - a)
        p.stdin.write(big.tobytes())
    p.stdin.close()
    p.wait()
    # son
    n = int((dur + 0.2) * SR)
    fx = np.zeros(n)
    mu = np.zeros(n)
    last = {}
    for (te, nm) in events:
        if nm == '_cut':
            if te > 0.05:
                place(fx, sfx.whoosh(0.18), te - 0.06, 0.35)
            continue
        if nm in SND and te - last.get(nm, -9) > 0.08:
            place(fx, SND[nm](), te, 0.8)
            last[nm] = te
    for (te, s, g) in extra_sfx:
        place(fx, s, te, g)
    if music:
        bed = sfx.chiptune(dur - 0.4, **music)
        bed[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
        place(mu, bed, 0, 0.3)
        place(mu, sfx.end_chord(60), dur - 1.2, 0.6)
    out = fx + mu
    out = out / max(1e-6, np.abs(out).max()) * 0.95
    w = wave.open(f'ga_{name}.wav', 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'gv_{name}.mp4', '-i', f'ga_{name}.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    f'out/{name}.mp4'], check=True)
    print(name, round(dur, 2))
