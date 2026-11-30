"""Voix de l'ordi (piper fr_FR-tom-medium) + effet haut-parleur PC."""
import numpy as np
from scipy.signal import butter, lfilter
from piper import PiperVoice, SynthesisConfig

VD = '/tmp/claude-0/-home-claude/1d913633-b6c6-58c9-a6e1-f5b89ce31c29/scratchpad/voice/vits-piper-fr_FR-tom-medium/'
SR = 44100
_v = {}


def voice():
    if 'v' not in _v:
        _v['v'] = PiperVoice.load(VD + 'fr_FR-tom-medium.onnx', config_path=VD + 'fr_FR-tom-medium.onnx.json',
                                  espeak_data_dir=VD + 'espeak-ng-data')
    return _v['v']


def say(text, ls=0.92):
    v = voice()
    cfg = SynthesisConfig(length_scale=ls, noise_scale=0.6, noise_w_scale=0.7)
    a = np.concatenate([np.frombuffer(c.audio_int16_bytes, np.int16) for c in v.synthesize(text, cfg)]).astype(np.float32) / 32768
    sr = v.config.sample_rate
    idx = np.where(np.abs(a) > 0.02)[0]
    if len(idx):
        a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.06 * sr)]
    b, aa = butter(2, [140 / (sr / 2), 6500 / (sr / 2)], 'band')
    y = lfilter(b, aa, a)
    y = 0.85 * y + 0.15 * (np.round(y * 48) / 48)
    y = y / max(1e-6, np.abs(y).max()) * 0.9
    n = int(len(y) * SR / sr)
    return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y)


def words_timing(display, st, en):
    """Répartit les mots affichés dans le segment au prorata des lettres."""
    ws = display.split()
    w = np.array([len(x) + 2 for x in ws], float)
    c = np.concatenate([[0], np.cumsum(w)]) / w.sum()
    return [(ws[i], st + c[i] * (en - st), st + c[i + 1] * (en - st)) for i in range(len(ws))]


def build(lines, t0=0.2):
    """lines: [dict(say=, show=, step=, gap_before=)] -> (audio, segs)"""
    t = t0
    parts, segs = [], []
    for L in lines:
        t += L.get('gap_before', 0.25)
        a = say(L['say'], L.get('ls', 0.92))
        en = t + len(a) / SR
        segs.append(dict(L, st=t, en=en, words=words_timing(L.get('show', L['say']), t, en)))
        parts.append((t, a))
        t = en
    total = np.zeros(int((t + 0.2) * SR))
    for st, a in parts:
        i = int(st * SR)
        total[i:i + len(a)] += a
    return total, segs
