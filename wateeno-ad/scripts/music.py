# Original score for the Wateeno ad, synthesised from scratch (no samples, no licences needed).
# 120 BPM (beat 0.5 s, bar 2 s) in A minor; sections are locked to the picture's beats in ad.html.
#   python3 music.py out/music.wav
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000; L = 88.0; N = int(L * SR)
rng = np.random.default_rng(7)
BEAT = .5
mixL = np.zeros(N + SR * 4); mixR = np.zeros(N + SR * 4); verb = np.zeros((N + SR * 4, 2)); duck_src = np.zeros(N + SR * 4)

def nf(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR / 2 - 100) / (SR / 2), 'low', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a / (SR / 2), b / (SR / 2)], 'band', output='sos'), x)
def add(sig, t, g=1.0, pan=0.0, send=0.0, duck=False):
    st = int(t * SR); n = min(len(sig), len(mixL) - st)
    if n <= 0: return
    s = sig[:n] * g; l, r = np.sqrt((1 - pan) / 2) * 1.41, np.sqrt((1 + pan) / 2) * 1.41
    tgt = (mixL, mixR) if not duck else (padL, padR)
    tgt[0][st:st + n] += s * l; tgt[1][st:st + n] += s * r
    if send: verb[st:st + n, 0] += s * l * send; verb[st:st + n, 1] += s * r * send
padL = np.zeros_like(mixL); padR = np.zeros_like(mixR)

_tab = {}
def saw(f, dur, detune=0.0):
    n = int(dur * SR); key = int(f * 4)
    if key not in _tab:
        H = max(1, int(18000 / f)); ph = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
        _tab[key] = sum(np.sin(k * ph) / k for k in range(1, min(H, 80) + 1)) * (2 / np.pi)
    tab = _tab[key]; ph0 = rng.random()
    idx = ((ph0 + np.arange(n) * f * (1 + detune) / SR) % 1) * 4096
    return tab[idx.astype(int)]
def sine(f, dur, ph=0): return np.sin(2 * np.pi * f * np.arange(int(dur * SR)) / SR + ph)
def adsr(n, a, d, s, r):
    a, d, r = int(a * SR), int(d * SR), int(r * SR); e = np.full(n, s, float)
    e[:a] = np.linspace(0, 1, a) if a else e[:a]
    e[a:a + d] = np.linspace(1, s, len(e[a:a + d]))
    if r: e[-r:] *= np.linspace(1, 0, len(e[-r:]))
    return e

CH = {'Am': [57, 60, 64], 'F': [53, 57, 60], 'C': [55, 60, 64], 'G': [55, 59, 62], 'Dm': [53, 57, 62], 'E': [56, 59, 64], 'Bb': [53, 58, 62], 'Fmaj7': [53, 57, 60, 64]}
ROOT = {'Am': 45, 'F': 41, 'C': 48, 'G': 43, 'Dm': 38, 'E': 40, 'Bb': 46, 'Fmaj7': 41}
# one chord per bar (bar b starts at 2b s)
PROG = {}
for b in range(45):
    t = b * 2
    if t < 70: PROG[b] = ['Am', 'F', 'C', 'G'][b % 4]
    elif t < 80: PROG[b] = ['Am', 'Bb', 'Am', 'E'][b % 4]
    else: PROG[b] = 'Am'
PROG[40], PROG[41], PROG[42], PROG[43], PROG[44] = 'F', 'G', 'Am', 'Am', 'Am'

def energy(t):  # 0..1 arrangement curve
    pts = [(0, .3), (4.5, .2), (11.75, .35), (29, .55), (38, .7), (40, 1), (54.9, 1), (55, 1), (61, .8), (67, .7), (68.35, .2), (69.15, .15), (77.4, .4), (77.5, .5), (80, .6), (83, .75), (88, .6)]
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])

# ---------- pads (whole piece) ----------
for b in range(45):
    t0 = b * 2; ch = PROG[b]; e = energy(t0)
    if t0 >= 88: break
    cut = 900 + 2600 * e if not (67 <= t0 < 69.15) else 700
    for m in CH[ch] + [CH[ch][0] + 12]:
        v = sum(saw(nf(m), 2.25, d) for d in (-.006, 0, .007)) / 3
        v = lp(v, cut) * adsr(len(v), .25, .4, .8, .35)
        add(v, t0, .055, pan=(m % 5 - 2) * .25, send=.6, duck=True)
# ---------- drone + sub (intro, coming soon) ----------
for (a, b_, m, g) in [(0, 11.5, 33, .22), (69.15, 80.2, 33, .22), (80, 88, 33, .12)]:
    d = b_ - a; v = (sine(nf(m), d) + .4 * sine(nf(m + 12), d) + .15 * lp(saw(nf(m), d), 400))
    env = np.minimum(1, np.minimum(np.arange(len(v)) / (SR * 1.5), (len(v) - np.arange(len(v))) / (SR * 1.2)))
    add(v * env, a, g, send=.2)
# ---------- kick / clap / hats ----------
def kick(g=1.0):
    n = int(.45 * SR); tt = np.arange(n) / SR; f = 45 + 110 * np.exp(-tt * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-tt * 7) + .3 * np.exp(-tt * 300) * rng.standard_normal(n) * .3) * g
def clap():
    n = int(.3 * SR); tt = np.arange(n) / SR; x = bp(rng.standard_normal(n), 900, 5000)
    e = np.exp(-tt * 18) + sum(np.exp(-(tt - d) * 200) * (tt >= d) for d in (.0, .012, .024)) * .6
    return x * e * .8
def hat(open_=False):
    n = int((.25 if open_ else .06) * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-tt * (12 if open_ else 70)) * .5
K, C, HC, HO = kick(), clap(), hat(), hat(True)
def drums_on(t): return (12.0 <= t < 68.35) or (80.0 <= t < 87.5)
for i in range(int(L / .125)):
    t = i * .125; beat = t / BEAT; e = energy(t)
    if not drums_on(t): continue
    on_beat = abs(beat - round(beat)) < 1e-6; bi = int(round(beat))
    if on_beat:
        if not (38.0 <= t < 40.0) and not (54.0 <= t < 55.0) or (t in (38.0, 38.5, 39.0, 54.0)):
            add(K, t, .9 * (.6 + .4 * e)); duck_src[int(t * SR):int(t * SR) + int(.3 * SR)] = np.maximum(duck_src[int(t * SR):int(t * SR) + int(.3 * SR)], np.exp(-np.arange(int(.3 * SR)) / (SR * .09)))
        if bi % 2 == 1 and t >= 29 and not (67.0 <= t < 69.15): add(C, t, .35 * e, send=.25)
    if t >= 15:
        off = abs((t % .5) - .25) < 1e-6
        if 40 <= t < 61: add(HO if off else HC, t, .15 if off else .09, pan=.3, send=.05)
        elif off: add(HO, t, .12 * e + .03, pan=.3, send=.1)
# snare rolls into the drops (29→31, 45→46, 70.5→72.5)
for a, b_ in [(38.5, 40.0), (54.0, 55.0), (75.5, 77.5)]:
    t = a
    while t < b_:
        p = (t - a) / (b_ - a); add(C, t, .12 + .3 * p, send=.2); t += .25 if p < .4 else (.125 if p < .75 else .0625)
# ---------- bass ----------
for i in range(int(L / .25)):
    t = i * .25
    if not ((11.75 <= t < 68.35) or (80.0 <= t < 87.5)): continue
    b = int(t // 2); r = ROOT[PROG[b]] - 12; e = energy(t)
    if t < 29 and (i % 2): continue
    m = r + (12 if (t >= 40 and t < 61 and i % 4 == 2) else 0)
    v = lp(saw(nf(m), .24) + .6 * sine(nf(m), .24), 300 + 900 * e) * adsr(int(.24 * SR), .004, .08, .7, .05)
    add(v, t, .32, duck=True)
# ---------- pluck arp ----------
for i in range(int(L / .125)):
    t = i * .125
    if not ((11.75 <= t < 67.0) or (81.0 <= t < 87.0) or (71 <= t < 77 and i % 4 == 0)): continue
    if t < 40 and i % 2: continue
    b = int(t // 2); ch = CH[PROG[b]]; pat = [0, 1, 2, 3, 2, 1, 3, 1]; k = pat[i % 8]
    m = (ch + [ch[0] + 12])[k] + 12 + (12 if (55 <= t < 61 and i % 8 >= 4) else 0)
    v = lp(saw(nf(m), .3), 2500 + 3000 * energy(t)) * np.exp(-np.arange(int(.3 * SR)) / (SR * .07))
    add(v, t, .07, pan=.35 if i % 2 else -.35, send=.35)
# ---------- gold bells on the leaderboard ----------
for i, t in enumerate(np.arange(55.0, 61.0, .5)):
    ch = CH[PROG[int(t // 2)]]; m = ch[i % 3] + 24
    n = int(1.2 * SR); tt = np.arange(n) / SR; v = (np.sin(2 * np.pi * nf(m) * tt) + .4 * np.sin(2 * np.pi * nf(m) * 2.76 * tt)) * np.exp(-tt * 3)
    add(v, t, .05, pan=(i % 3 - 1) * .5, send=.6)
# ---------- risers + big hits (musical) ----------
def riser(d):
    n = int(d * SR); tt = np.arange(n) / SR; p = tt / d; x = rng.standard_normal(n)
    f = 200 + 1800 * p ** 2; tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25
    return ((1 - p) * lp(x, 900) + p * hp(x, 2500) + tone) * p ** 2.2 * 1.3
for end, d in [(0.5, .5), (7.0, 2.2), (40.0, 2.0), (55.0, 1.0), (77.5, 2.5), (80.0, 1.0)]:
    add(riser(d), end - d, .22, send=.4)
def boomhit():
    n = int(3.0 * SR); tt = np.arange(n) / SR; f = 38 + 60 * np.exp(-tt * 10)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.4) + lp(rng.standard_normal(n), 1500) * np.exp(-tt * 6) * .25
BH = boomhit()
for t, g in [(0.5, .3), (1.0, .3), (1.5, .32), (2.0, .36), (2.5, .25), (7.0, .55), (40.0, .45), (55.0, .4), (77.5, .6), (83.0, .4)]:
    add(BH, t, g, send=.3)
# ending: a held Am(add9) chord that rings out
for m in [45, 57, 60, 64, 71]:
    v = sum(saw(nf(m), 5.0, d) for d in (-.005, .005)) / 2
    v = lp(v, 1800) * adsr(len(v), .05, 1.0, .5, 2.5); add(v, 83.0, .07, send=.7)

# ---------- sidechain, reverb, master ----------
duck = 1 - .55 * lp(duck_src, 40)
mixL += padL * duck; mixR += padR * duck
ir_n = int(2.8 * SR); tt = np.arange(ir_n) / SR
ir = np.stack([rng.standard_normal(ir_n), rng.standard_normal(ir_n)], 1) * np.exp(-tt * 2.2)[:, None]
ir[:, 0] = lp(ir[:, 0], 6000); ir[:, 1] = lp(ir[:, 1], 6000)
wet = np.stack([fftconvolve(verb[:, 0], ir[:, 0])[:len(mixL)], fftconvolve(verb[:, 1], ir[:, 1])[:len(mixL)]], 1) * .06
out = np.stack([mixL, mixR], 1) + wet
out = out[:N]; out = hp(out.T, 28).T
fo = int(1.5 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = np.tanh(out * 1.2) / 1.2
out *= 10 ** (-1.5 / 20) / np.abs(out).max()
import subprocess
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[1]], input=out.astype(np.float32).tobytes(), check=True)
print('music ->', sys.argv[1])
