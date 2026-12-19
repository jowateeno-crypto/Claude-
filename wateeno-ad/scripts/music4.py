# Trailer score for the Wateeno teaser (v4), synthesised from scratch (no samples, no licences needed).
# 120 BPM (beat 0.5 s, bar 2 s) in A minor; every section is locked to the beats in ad.html (T).
#   python3 music4.py out/music.wav
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000; L = 82.0; N = int(L * SR)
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

# ---------- instruments ----------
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
def heartbeat():  # lub-dub
    def thump(f0, d):
        n = int(d * SR); tt = np.arange(n) / SR; f = f0 + 40 * np.exp(-tt * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 12)
    a = thump(55, .35); b = thump(48, .35) * .7; out = np.zeros(int(.7 * SR)); out[:len(a)] += a; s = int(.22 * SR); out[s:s + len(b)] += b
    return lp(out, 220)
def tick(hi=True):
    n = int(.04 * SR); tt = np.arange(n) / SR
    return bp(rng.standard_normal(n), 2500 if hi else 1500, 7000) * np.exp(-tt * 160) * .9
def braam(root, d=3.5):  # big detuned low brass, the filter opens then closes
    n = int(d * SR); tt = np.arange(n) / SR; v = np.zeros(n)
    for m in (root, root + 7, root + 12):
        v += sum(saw(nf(m), d, dt) for dt in (-.01, -.003, .004, .011)) / 4
    cut = 200 + 2600 * np.exp(-tt * 1.6) * (1 - np.exp(-tt * 18))
    out = np.zeros(n); blk = int(.01 * SR)
    for i in range(0, n, blk): out[i:i + blk] = lp(v[max(0, i - 400):i + blk], cut[i])[-len(v[i:i + blk]):]
    return np.tanh(out * 1.6) * np.minimum(1, (n - np.arange(n)) / (SR * 1.2))
def boomhit(d=3.0):
    n = int(d * SR); tt = np.arange(n) / SR; f = 38 + 60 * np.exp(-tt * 10)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.4) + lp(rng.standard_normal(n), 1500) * np.exp(-tt * 6) * .25
def riser(d):
    n = int(d * SR); tt = np.arange(n) / SR; p = tt / d; x = rng.standard_normal(n)
    f = 200 + 1800 * p ** 2; tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25
    return ((1 - p) * lp(x, 900) + p * hp(x, 2500) + tone) * p ** 2.2 * 1.3
def reverse_swell(d):
    n = int(d * SR); p = np.arange(n) / n; v = sum(saw(nf(m), d, .004) for m in (57, 64, 69)) / 3
    k = p ** 3; return (lp(v, 600) * (1 - k) + lp(v, 4600) * k) * p ** 3
K, C, HC, HO, HB, BH = kick(), clap(), hat(), hat(True), heartbeat(), boomhit()
def side(t, d=.3):
    st = int(t * SR); duck_src[st:st + int(d * SR)] = np.maximum(duck_src[st:st + int(d * SR)], np.exp(-np.arange(len(duck_src[st:st + int(d * SR)])) / (SR * .09)))

# ---------- arrangement (matches T in ad.html) ----------
PROG = {}
for b in range(42):
    t = b * 2
    if t < 14: PROG[b] = 'Am'
    elif t < 66: PROG[b] = ['Am', 'F', 'C', 'G'][b % 4]
    elif t < 75: PROG[b] = ['Am', 'Bb', 'Am', 'E'][b % 4]
    else: PROG[b] = ['F', 'G', 'Am', 'Am'][min(3, b - 37)] if b >= 37 else 'Am'
def energy(t):
    pts = [(0, .15), (9, .25), (14.5, .35), (27, .5), (36.2, .65), (38, 1), (52.5, 1), (58, .75), (65.7, .25), (73, .4), (75, .55), (82, .5)]
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])

# cold open: drone, heartbeats, a reverse swell into the implosion
for (a, b_, m, g) in [(0, 9.5, 33, .26), (9.0, 14.6, 33, .18), (65.75, 75.2, 33, .24)]:
    d = b_ - a; v = (sine(nf(m), d) + .4 * sine(nf(m + 12), d) + .15 * lp(saw(nf(m), d), 400))
    env = np.minimum(1, np.minimum(np.arange(len(v)) / (SR * 1.5), (len(v) - np.arange(len(v))) / (SR * 1.2)))
    add(v * env, a, g, send=.25)
for t in (0.5, 2.5, 4.5, 6.0, 6.75): add(HB, t, .75 if t < 6 else .9)
add(reverse_swell(1.5), 6.0, .12, send=.6)
add(riser(1.5), 6.0, .22, send=.4)
# title: braam on the logo, airy pad, riser into the portal
for t, g in [(7.5, .55), (10.0, .6), (73.0, .62)]: add(braam(33), t, g, send=.35); add(BH, t, .55, send=.3)
add(riser(1.0), 9.0, .2, send=.4); add(riser(1.0), 13.5, .2, send=.4)
# ticking clock in the open and in the mystery section
for t in np.arange(3.5, 7.5, .5): add(tick(int(t * 2) % 2 == 0), t, .25)
for t in np.arange(36.25, 38.0, .25): add(tick(True), t, .35)
for t in np.arange(66.0, 73.0, .5): add(tick(int(t * 2) % 2 == 0), t, .22)
# pads (from chapter 01)
for b in range(42):
    t0 = b * 2
    if t0 >= 82 or t0 < 14: continue
    ch = PROG[b]; e = energy(t0)
    cut = 900 + 2600 * e if not (65.75 <= t0 < 75) else 650
    for m in CH[ch] + [CH[ch][0] + 12]:
        v = sum(saw(nf(m), 2.25, d) for d in (-.006, 0, .007)) / 3
        v = lp(v, cut) * adsr(len(v), .25, .4, .8, .35); add(v, t0, .05, pan=(m % 5 - 2) * .25, send=.6, duck=True)
# drums: soft pulse in 01-02, full kit on the drop, lighter for the community, beat back for the brand
def drums(t): return (15.75 <= t < 36.25) or (38.0 <= t < 65.75) or (76.0 <= t < 81.5)
for i in range(int(L / .125)):
    t = i * .125; e = energy(t)
    if not drums(t): continue
    beat = t / BEAT; on = abs(beat - round(beat)) < 1e-6; bi = int(round(beat))
    if on: add(K, t, .85 * (.55 + .45 * e)); side(t)
    if on and bi % 2 == 1 and t >= 27: add(C, t, .33 * e, send=.25)
    off = abs((t % .5) - .25) < 1e-6
    if 38 <= t < 58: add(HO if off else HC, t, .14 if off else .08, pan=.3, send=.05)
    elif off and t >= 20.5: add(HO, t, .1 * e + .03, pan=.3, send=.1)
for a, b_ in [(37.0, 38.0), (52.0, 52.5)]:
    t = a
    while t < b_:
        p = (t - a) / (b_ - a); add(C, t, .12 + .3 * p, send=.2); t += .25 if p < .4 else (.125 if p < .75 else .0625)
# bass
for i in range(int(L / .25)):
    t = i * .25
    if not ((14.5 <= t < 36.25) or (38.0 <= t < 65.75) or (76.0 <= t < 81.5)): continue
    b = int(t // 2); r = ROOT[PROG[b]] - 12; e = energy(t)
    if t < 27 and (i % 2): continue
    m = r + (12 if (38 <= t < 58 and i % 4 == 2) else 0)
    v = lp(saw(nf(m), .24) + .6 * sine(nf(m), .24), 300 + 900 * e) * adsr(int(.24 * SR), .004, .08, .7, .05); add(v, t, .32, duck=True)
# pulse arp: 8ths in 01-02, 16ths on the drop
for i in range(int(L / .125)):
    t = i * .125
    if not ((14.5 <= t < 36.25) or (38.0 <= t < 65.0) or (76.5 <= t < 81.0)): continue
    if t < 38 and i % 2: continue
    b = int(t // 2); ch = CH[PROG[b]]; k = [0, 1, 2, 3, 2, 1, 3, 1][i % 8]
    m = (ch + [ch[0] + 12])[k] + 12 + (12 if (52.5 <= t < 58 and i % 8 >= 4) else 0)
    v = lp(saw(nf(m), .3), 2500 + 3000 * energy(t)) * np.exp(-np.arange(int(.3 * SR)) / (SR * .07)); add(v, t, .065, pan=.35 if i % 2 else -.35, send=.35)
# gold bells on the leaderboard
for i, t in enumerate(np.arange(52.5, 58.0, .5)):
    ch = CH[PROG[int(t // 2)]]; m = ch[i % 3] + 24; n = int(1.2 * SR); tt = np.arange(n) / SR
    add((np.sin(2 * np.pi * nf(m) * tt) + .4 * np.sin(2 * np.pi * nf(m) * 2.76 * tt)) * np.exp(-tt * 3), t, .05, pan=(i % 3 - 1) * .5, send=.6)
# risers + hits on the cuts
for end, d in [(14.5, 1.0), (27.0, 1.0), (38.0, 1.6), (52.5, 1.0), (58.0, 1.0), (73.0, 2.5), (75.25, 1.0)]: add(riser(d), end - d, .2, send=.4)
for t, g in [(14.5, .4), (27.0, .4), (36.5, .3), (37.0, .33), (37.5, .36), (38.0, .6), (52.5, .45), (58.0, .4), (75.25, .5)]: add(BH, t, g, send=.3)
# ending chord
for m in [45, 57, 60, 64, 71]:
    v = sum(saw(nf(m), 5.0, d) for d in (-.005, .005)) / 2; add(lp(v, 1800) * adsr(len(v), .05, 1.0, .5, 2.5), 77.0, .065, send=.7)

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
