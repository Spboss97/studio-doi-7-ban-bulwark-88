"""The sounds of the bosses, the side bosses, the elites and the creatures of the fields: how each of them moves, what voice it has, and what each of its skills sounds like. And Cai: his feet on every ground, his voice, what he picks up, wears and opens. Everything is reckoned here, no recording is used.

    python tuyen/tieng-trum.py              all of them into am/trum/
    python tuyen/tieng-trum.py chieu-tide   those whose names begin so
    python tuyen/tieng-trum.py --ten        only the names

am/NAME.ogg, from ComfyUI (tuyen/am-thanh.py), comes before am/trum/NAME.ogg: scripts/sound.gd looks there first.
WHO is 01 to 11 for the kings (11: the Gatekeeper), p01 to p10 for the side bosses, ta_KIND for the elites, KIND for their plain kin (these have no dong-, and vung- by the weapon: SW). For each of them:
    buoc-WHO  one foot comes down      vung-WHO  an arm, a weapon, a tail, a wing goes fast      dong-WHO  what he wears and is made of moves
    keu-WHO   a short cry              dau-WHO   he is hurt                                     chet-WHO  he falls
    gam-WHO   he roars                 doi-WHO   his second life begins (bosses only)           truot-WHO he slides or digs
chan-GROUND is one step of Cai on it, cai-WHAT his own voice and moves; the rest of his (THINGS) by the names that tuyen/am-thanh.py has for them.
chieu-SKILL is the moment a skill strikes, on top of the sound of its element (no-, gom-). Needs numpy, scipy, soundfile; no graphics card."""
import os, sys, zlib
from multiprocessing import Pool
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt, istft, stft

SR = 44100; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "am", "trum"); R = np.random.default_rng(0)
N = lambda d: max(1, int(d * SR)); tt = lambda d: np.arange(N(d)) / SR
noise = lambda d: R.standard_normal(N(d)); u = lambda a, b: R.uniform(a, b)
def band(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, min(hi, SR * .45)], "band", fs=SR, output="sos"), x)
    return sosfilt(butter(o, lo or min(hi, SR * .45), "high" if lo else "low", fs=SR, output="sos"), x)
def env(d, a=.004, r=None, k=4.0):      # up in a, then dying away
    t = tt(d); e = np.exp(-k * np.maximum(t - a, 0) / (r or d)); return e * np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (t[-1] - t) / min(.03, d / 4) + 1e-9)
def arch(d, at=.4, p=1.6): t = np.linspace(0, 1, N(d)); return np.where(t < at, t / at, (1 - t) / (1 - at)) ** p
def line(d, pts): return np.interp(np.linspace(0, 1, N(d)), np.linspace(0, 1, len(pts)), pts)
def slow(d, f, lo=0., hi=1.): k = max(4, int(d * f) + 3); return np.interp(np.linspace(0, k - 1, N(d)), np.arange(k), R.uniform(lo, hi, k))
def fat(x, g=2.0): m = np.max(np.abs(x)) + 1e-9; return np.tanh(x / m * g) / np.tanh(g)
def unit(x): return x / (np.max(np.abs(x)) + 1e-9)
def mix(*parts):      # (second, how loud, sound), ...
    n = max(N(a) + len(x) for a, _, x in parts); y = np.zeros(n)
    for a, g, x in parts: i = N(a) if a > 0 else 0; y[i:i + len(x)] += g * unit(x)
    return y
def room(x, d=1.2, much=.3, dark=3500):      # stone walls give it back
    t = tt(d); ir = band(R.standard_normal(len(t)) * np.exp(-6.0 * t / d), None, dark); ir[:N(.012)] = 0; w = fftconvolve(x, ir / np.sqrt(np.sum(ir ** 2))); y = np.pad(x, (0, len(ir) - 1)); return y + much * w * (np.std(x) / (np.std(w) + 1e-9)) * 1.6

# ---------------------------------------------------------------- what things are made of: partials, how long they ring, how much noise, from where the noise
MAT = {"da": ([1, 1.58, 2.24, 2.92, 4.1], .05, 1.0, (200, 3200)), "go": ([1, 2.1, 3.6, 5.2], .07, .5, (200, 2500)), "sat": ([1, 1.71, 2.43, 3.38, 4.6, 6.1, 7.9], .28, .35, (900, 7000)), "thep": ([1, 1.41, 2.09, 2.56, 3.81, 5.4], .75, .15, (2500, 11000)),
       "bang": ([1, 2.32, 4.25, 6.63], .16, .4, (3000, 13000)), "xuong": ([1, 2.76, 4.9, 7.1], .035, .5, (600, 5000)), "thit": ([1, 1.4], .05, 1.4, (80, 900)), "bun": ([1, 1.3], .05, 1.8, (100, 1400)), "dat": ([1, 1.6], .05, 1.5, (90, 1600)), "xu": ([1, 1.52, 2.3, 3.1], .14, .1, (4000, 12000))}
def hit(m, f, d=.5, soft=0.0):
    part, ring, nz, (lo, hi) = MAT[m]; t = tt(d); y = np.zeros(len(t))
    for i, p in enumerate(part):
        q = f * p * u(.985, 1.015)
        if q < SR * .45: y += np.sin(2 * np.pi * q * t + u(0, 6)) * np.exp(-t / (ring * (1.0 if i == 0 else 1 / (1 + .5 * i)))) / (1 + .7 * i)
    k = np.exp(-t / (.018 + .02 * soft)); a = np.minimum(1, t / (.001 + .012 * soft)); return a * (unit(y) + nz * unit(band(noise(d), lo, hi) * k)) * np.minimum(1, (t[-1] - t) / .02)
def debris(m, f, n, d, first=0.0, small=2.0):      # n pieces fall, fewer and fewer
    y = np.zeros(N(first + d + .5))
    for _ in range(n): a = first + d * u(0, 1) ** 1.8; x = hit(m, f * u(1, small ** 2), .28) * u(.25, 1) * (1 - .6 * (a - first) / d); i = N(a); y[i:i + len(x)] += x[:len(y) - i]
    return y
def boom(f=55, d=1.2, drop=2.6, k=2.6):
    t = tt(d); q = f * (1 + (drop - 1) * np.exp(-t * 22)); y = fat(np.sin(2 * np.pi * np.cumsum(q) / SR) * env(d, .002, d, 5), k); return y + .5 * unit(band(noise(d), None, f * 7) * env(d, .003, d * .4, 5))
def sweep(d, pts, wide=.7, e=None):      # noise whose middle wanders over pts (Hz)
    f, t, Z = stft(noise(d + .1), SR, nperseg=1024, noverlap=768); c = np.interp(np.linspace(0, 1, Z.shape[1]), np.linspace(0, 1, len(pts)), np.log2(pts)); g = np.exp(-.5 * ((np.log2(np.maximum(f, 20))[:, None] - c[None]) / wide) ** 2); _, y = istft(Z * g, SR, nperseg=1024, noverlap=768); y = np.pad(y, (0, max(0, N(d) - len(y))))[:N(d)]; return y * (arch(d) if e is None else np.interp(np.linspace(0, 1, len(y)), np.linspace(0, 1, len(e)), e))
def whoosh(d=.4, f=600, size=1.0): return sweep(d, [f * .5, f * 1.5, f * .6], .55 * size, arch(d, .5, 2.0))
def rumble(d, f=70): return band(noise(d), 25, f * 2) * slow(d, 14, .4, 1) * arch(d, .25, .8)
def flame(d, a=.05): return (band(noise(d), 90, 900) * slow(d, 18, .3, 1) + .35 * band(noise(d), 900, 5000) * slow(d, 30, 0, 1)) * env(d, a, d, 3.2) + .5 * crackle(d, 26)
def crackle(d, rate=30, lo=1200): y = np.zeros(N(d)); i = R.integers(0, len(y), int(rate * d) + 1); y[i] = R.uniform(-1, 1, len(i)) ** 3; return unit(fftconvolve(y, noise(.012) * env(.012, .0005, .012, 5))[:len(y)] if lo < 0 else band(fftconvolve(y, noise(.012) * env(.012, .0005, .012, 5))[:len(y)], lo))
def zap(d, f=70):      # lightning: a hard crack, then it buzzes and spits
    t = tt(d); s = np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .15 * slow(d, 40, -1, 1))) / SR)) * (slow(d, 45) > .35); return (band(s * 1.0, 700, 9000) + .8 * band(noise(d) * (slow(d, 70) > .6), 1500)) * env(d, .001, d, 3) + 1.4 * band(noise(d), 300) * env(d, .0005, .06, 4)
def bubbles(d, n, f=500):
    y = np.zeros(N(d + .2))
    for _ in range(n): L = u(.03, .11); t = tt(L); q = f * u(.5, 2.2); x = np.sin(2 * np.pi * (q * t + q * 3.0 * t * t)) * np.sin(np.pi * t / L) ** .7 * u(.3, 1); i = N(d * u(0, 1)); y[i:i + len(x)] += x
    return y
def water(d, big=1.0): return mix((0, 1, sweep(d, [500, 2600, 1100, 500], 1.3, env(d, .03, d, 3.6))), (0, .5, bubbles(d, int(16 * d * big) + 3, 700 / big)), (0, .5, band(noise(d), 60, 350) * env(d, .02, d * .6, 4)))
def chain(d, n, f=1900): return mix((0, 1, debris("sat", f, n, d, 0, 1.35)), (.01, .3, debris("thep", f * 1.7, n // 2, d, 0, 1.2)))
def creak(d, f=420, lo=18, hi=60, m="go"):      # it sticks and slips
    q = line(d, [lo, hi, u(*sorted((lo, hi))), hi * .8, lo]) * slow(d, 9, .7, 1.3); ph = np.cumsum(q) / SR; p = np.diff(np.floor(ph), prepend=0) * R.uniform(.5, 1, N(d)); y = np.zeros(N(d))
    for i, k in enumerate(MAT[m][0][:4]): t = tt(.06); y += fftconvolve(p, np.sin(2 * np.pi * f * k * t) * np.exp(-t / .012))[:len(y)] / (1 + i * .6)
    return y * arch(d, .4, .7)
def flap(n, f=260, gap=.11, d=.16): return sum_([(i * gap * u(.85, 1.15), u(.6, 1), sweep(d, [f * 2.2, f, f * .7], .8, env(d, .02, d, 4))) for i in range(n)])
def sum_(l): return mix(*l)
def bell(f, d=2.6, dark=0.0):
    t = tt(d); return sum(a * np.sin(2 * np.pi * f * p * t * (1 + s) + u(0, 6)) * np.exp(-t * k / d) for p, a, k in [(.5, .7, 2.6), (1, 1, 3.6), (1.19, .8, 4), (1.5, .45, 5), (2, .8, 5), (2.51, .35 * (1 - dark), 8), (3.01, .3 * (1 - dark), 10), (4.2, .22 * (1 - dark), 14)] for s in (0, .0016)) * np.minimum(1, t / .002) + .5 * hit("sat", f * 5.3, d) * (1 - dark)
def drum(f=52, d=1.0): t = tt(d); return fat(sum(a * np.sin(2 * np.pi * np.cumsum(f * p * (1 + .5 * np.exp(-t * 30))) / SR) * np.exp(-t * k) for p, a, k in [(1, 1, 4.5), (1.59, .6, 7), (2.14, .4, 10), (2.65, .25, 14)]), 1.8) + .35 * band(noise(d), 200, 2500) * env(d, .001, .04, 4)
def choir(d, f, minor=True, men=True):      # voices without words, far away
    y = np.zeros(N(d))
    for k in (1, 1.189 if minor else 1.26, 1.498, 2):
        for _ in range(3): y += voice(d, [f * k * u(.994, 1.006)] * 3, [(600, 90), (900, 110), (2600, 180)] if men else [(700, 100), (1200, 130), (3000, 200)], 0.0, .1, 5.2)
    return y * arch(d, .3, .8)
def voice(d, pitch, vowel, rough=.5, breath=.3, shake=0.0, sub=0.0):      # a throat: pitch over time, the hollows of the mouth, how raw it is
    f = line(d, pitch) * (1 + .012 * slow(d, 22, -1, 1) * (1 + 5 * rough)) * (1 + .014 * np.sin(2 * np.pi * shake * tt(d)) if shake else 1); ph = np.cumsum(f) / SR; s = 2 * (ph % 1) - 1; s = s - .5 * np.roll(s, 24)
    if sub: s = s * (1 - sub + sub * (np.floor(ph) % 2)) + sub * (2 * ((ph / 2) % 1) - 1)
    if rough: s = s * (1 - .75 * rough * slow(d, 60 + 40 * rough, 0, 1)) + rough * .5 * noise(d) * np.maximum(0, s)
    s = s + breath * noise(d); y = np.zeros(len(s))
    for i, (c, w) in enumerate(vowel): y += band(s, max(30, c - w), c + w) / (1 + .45 * i)
    return fat(y + .12 * s, 1.0 + 2.2 * rough) if rough else y
AH = lambda k: [(750 / k, 160 / k), (1200 / k, 200 / k), (2600 / k, 300 / k), (3600 / k, 400 / k)]; OH = lambda k: [(480 / k, 110 / k), (850 / k, 140 / k), (2500 / k, 250 / k)]; EH = lambda k: [(520 / k, 120 / k), (1800 / k, 220 / k), (2700 / k, 280 / k)]      # k: how much larger than a man's his mouth is
def cry(d, pitch, k=1.5, rough=.6, breath=.35, v=AH, shake=0.0, sub=.3, a=.25): return voice(d, pitch, v(k), rough, breath, shake, sub) * arch(d, a, .55)
def hiss(d, f=4500, at=.3): return sweep(d, [f * .7, f, f * .8], .5) * (1 + .6 * slow(d, 30, -1, 1)) * arch(d, at, .8) if d > .05 else noise(d)
def wail(d, pts, k=.9): return voice(d, pts, OH(k), 0.0, .35, 6.0) * arch(d, .35, .8)
def caw(d=.35, f=520): return voice(d, [f, f * 1.25, f * .8], [(1100, 200), (1900, 260), (3300, 400)], .9, .5) * arch(d, .2, .5)
def crows(n, d): return sum_([(u(0, d), u(.35, 1), caw(u(.2, .38), u(420, 700))) for _ in range(n)])
def screech(d, f=2600): return voice(d, [f, f * 1.4, f * .9], [(f * 1.2, f * .4), (f * 2.2, f * .5)], .8, .4) * arch(d, .15, .6)
def clicks(n, d, f=2200): return debris("xuong", f, n, d, 0, 1.3)
def tear(d, f=2400): return band(noise(d) * (slow(d, 160) > .45), f * .5, f * 2.4) * arch(d, .3, .8)
def back(x): return x[::-1].copy()
def glass(n, d, f=1700): return debris("bang", f, n, d, 0, 1.9)
def dark(x, f): return band(x, None, f)

# ---------------------------------------------------------------- the bodies. b: a foot, v: a fast limb, d: what he wears; g: his voice as cry(seconds, how high); each called anew for every take
def step(m, f, low, more=None, loud=.8): return lambda: mix((0, loud, boom(low * u(.95, 1.05), .32, 2.2)), (0, .75, hit(m, f * u(.9, 1.1), .3, .4)), (.01, .3, hit("dat", 120, .2, .6)), *((more(),) if more else ()))
def swing(d, f, size=1.0, more=None): return lambda: mix((0, 1, whoosh(d * u(.92, 1.08), f * u(.9, 1.1), size)), *((more(),) if more else ()))
stir = lambda *l: lambda: mix(*[(q[0], q[1], q[2]()) for q in l])
W = {
 "01": dict(b=step("go", 210, 62, lambda: (.03, .3, hit("xuong", 700, .15))), v=swing(.42, 480, 1.0, lambda: (.08, .3, creak(.3, 380))), d=stir((0, .8, lambda: creak(.45, 300, 14, 40)), (.1, .35, lambda: bell(1650 * u(.95, 1.05), .6)), (.15, .4, lambda: debris("da", 500, 4, .3))),
            g=lambda d, p: mix((0, 1, cry(d, [95 * p, 170 * p, 150 * p, 80 * p], 2.0, .45, .45, OH, 0, .25)), (.1, .3, cry(d * .9, [190 * p, 330 * p, 300 * p, 150 * p], 1.6, .3, .5, AH)), (0, .25, creak(d, 260, 12, 34)))),
 "02": dict(b=step("go", 130, 58, lambda: (.02, .5, water(.35, .7))), v=swing(.5, 380, 1.1, lambda: (.15, .35, water(.35))), d=stir((0, 1, lambda: creak(.6, 210, 9, 30)), (.2, .35, lambda: debris("xu", 2600, 4, .25)), (.1, .2, lambda: bubbles(.4, 5, 350))),
            g=lambda d, p: mix((0, .9, cry(d, [55 * p, 78 * p, 62 * p, 44 * p], 2.3, .35, .3, OH, 3.0, .4)), (0, .7, creak(d, 170, 7, 26)), (.1, .4, bubbles(d, int(14 * d), 260)))),
 "03": dict(b=step("da", 160, 46, lambda: (.04, .35, debris("da", 600, 4, .15))), v=swing(.55, 330, 1.2, lambda: (.1, .3, creak(.35, 240, 40, 90, "da"))), d=stir((0, 1, lambda: creak(.5, 190, 50, 120, "da")), (.1, .5, lambda: chain(.4, 6, 1300)), (.2, .3, lambda: debris("da", 700, 5, .25))),
            g=lambda d, p: mix((0, .8, cry(d, [48 * p, 66 * p, 60 * p, 40 * p], 2.6, .9, .25, OH, 0, .5)), (0, .8, creak(d, 150, 35, 110, "da")), (.2, .35, debris("da", 420, int(9 * d), d * .8)))),
 "04": dict(b=lambda: mix((0, 1, sweep(.45, [700, 1500, 800], .8)), (0, .6, rumble(.45, 60)), (.05, .4, clicks(9, .35, 1500))), v=swing(.5, 420, 1.2, lambda: (.12, .45, water(.4, .8))), d=stir((0, 1, lambda: clicks(16, .5, 1700)), (0, .5, lambda: hiss(.5, 3600))),
            g=lambda d, p: mix((0, .9, hiss(d, 3800)), (.05, 1, cry(d * .95, [70 * p, 120 * p, 100 * p, 60 * p], 2.2, .85, .4, EH, 0, .5)), (d * .3, .4, clicks(int(20 * d), d * .6, 1900)))),
 "05": dict(b=step("da", 260, 66, lambda: (.02, .4, sweep(.25, [900, 1800, 900], .8))), v=swing(.42, 620, 1.0, lambda: (.02, .4, tear(.3, 1500))), d=stir((0, .9, lambda: tear(.4, 1900)), (.1, .4, lambda: bell(980 * u(.97, 1.03), .8, .3)), (.05, .3, lambda: chain(.3, 4, 2300))),
            g=lambda d, p: mix(*[(i * d * .17, .95 - .1 * i, cry(d * .2, [118 * p * (1 - .05 * i), 92 * p * (1 - .05 * i)], 1.25, .35, .4, AH, 0, .2)) for i in range(5)], (d * .1, .35, choir(d * .9, 73 * p)))),
 "06": dict(b=step("bang", 900, 74, lambda: (0, .8, tear(.18, 3000))), v=swing(.38, 1200, .8, lambda: (.08, .5, glass(5, .3, 2600))), d=stir((0, 1, lambda: glass(10, .5, 2300)), (0, .3, lambda: sweep(.5, [2500, 5000, 3000], .6))),
            g=lambda d, p: mix((0, 1, voice(d, [420 * p, 700 * p, 620 * p, 380 * p], AH(.85), .12, .5, 5.5) * arch(d, .35, .7)), (.05, .5, voice(d * .95, [424 * p, 742 * p, 650 * p, 384 * p], OH(.8), 0, .3, 6.2) * arch(d * .95, .4, .7)), (0, .35, glass(int(12 * d), d, 1900)), (0, .3, sweep(d, [900, 2200, 1200], .7)))),
 "07": dict(b=step("sat", 240, 50, lambda: (.03, .35, hiss(.25, 5200))), v=swing(.55, 340, 1.2, lambda: (.1, .35, zap(.3, 95))), d=stir((0, 1, lambda: debris("sat", 420, 6, .4, 0, 1.4)), (.15, .45, lambda: hiss(.35, 5600)), (.1, .2, lambda: zap(.25, 110))),
            g=lambda d, p: mix((0, 1, cry(d, [70 * p, 115 * p, 105 * p, 62 * p], 1.9, .75, .35, AH, 0, .35)), (0, .5, flame(d, .3)), (d * .35, .35, zap(d * .5, 100)), (d * .7, .3, hiss(d * .3, 5000)))),
 "08": dict(b=step("sat", 520, 60, lambda: (.03, .3, chain(.15, 3, 2400))), v=swing(.36, 780, .9, lambda: (.0, .5, flap(1, 420))), d=stir((0, .9, lambda: flap(3, 520, .09)), (.05, .6, lambda: chain(.35, 5, 2100))),
            g=lambda d, p: mix((0, .85, dark(cry(d, [82 * p, 128 * p, 110 * p, 70 * p], 1.4, .5, .6, OH, 0, .3), 2600)), (.05, .6, crows(int(5 * d) + 1, d * .75)), (0, .35, flap(int(6 * d) + 1, 380, .12)))),
 "09": dict(b=step("dat", 90, 38, lambda: (.03, .4, debris("da", 520, 6, .25))), v=swing(.7, 230, 1.4, lambda: (.05, .5, flap(1, 170, .2, .45))), d=stir((0, 1, lambda: clicks(14, .6, 800)), (0, .45, lambda: flame(.6)), (.1, .4, lambda: creak(.45, 160, 20, 50, "da"))),
            g=lambda d, p: mix((0, 1, cry(d, [46 * p, 88 * p, 76 * p, 40 * p], 2.9, .85, .4, AH, 0, .6)), (.03, .55, cry(d * .95, [92 * p, 190 * p, 150 * p, 80 * p], 2.2, .9, .5, EH, 0, .4)), (d * .25, .55, flame(d * .75, .2)))),
 "10": dict(b=step("sat", 330, 54, lambda: (.02, .4, hit("da", 260, .25))), v=swing(.46, 520, 1.0, lambda: (.06, .45, flame(.35, .08))), d=stir((0, 1, lambda: debris("sat", 640, 6, .4, 0, 1.5)), (.1, .4, lambda: hit("thep", 1450 * u(.95, 1.05), .7)), (0, .3, lambda: tear(.35, 900))),
            g=lambda d, p: room(mix((0, 1, dark(cry(d, [58 * p, 74 * p, 68 * p, 50 * p], 1.6, .55, .4, OH, 0, .5), 2400)), (.02, .4, cry(d, [116 * p, 150 * p, 136 * p, 98 * p], 1.3, .4, .7, OH)), (0, .3, choir(d, 55 * p))), 1.4, .4)),
 "11": dict(b=step("sat", 190, 48, lambda: (.02, .5, hit("da", 180, .3))), v=swing(.56, 340, 1.2, lambda: (.1, .5, chain(.35, 6, 1500))), d=stir((0, 1, lambda: debris("xu", 2100, 9, .45, 0, 1.4)), (.05, .6, lambda: creak(.55, 330, 25, 70, "sat"))),
            g=lambda d, p: room(mix((0, .9, cry(d, [52 * p, 70 * p, 60 * p, 44 * p], 2.0, .6, .3, OH, 0, .5)), (0, .8, creak(d, 260, 14, 62, "sat")), (d * .8, .5, hit("sat", 140, .8))), 1.6, .4)),
 "p01": dict(b=step("go", 340, 84, lambda: (0, .9, tear(.2, 2600)), .5), v=swing(.36, 900, .8, lambda: (.12, .35, hit("thep", 1900, .5))), d=stir((0, 1, lambda: tear(.45, 3000)), (.05, .4, lambda: creak(.4, 520, 14, 45))),
             g=lambda d, p: mix((0, .9, voice(d, [150 * p, 260 * p, 230 * p, 120 * p], AH(1.0), .85, 1.1) * arch(d, .3, .6)), (0, .5, tear(d, 2500)), (d * .35, .4, caw(.35)), (0, .3, creak(d, 480, 10, 40)))),
 "p02": dict(b=step("go", 105, 48, lambda: (.03, .5, tear(.25, 700))), v=swing(.55, 360, 1.2, lambda: (.05, .55, tear(.4, 1500))), d=stir((0, 1, lambda: creak(.7, 150, 8, 30)), (.1, .5, lambda: tear(.5, 2100))),
             g=lambda d, p: mix((0, 1, creak(d, 120, 6, 34)), (0, .8, cry(d, [44 * p, 60 * p, 54 * p, 38 * p], 3.0, .3, .5, OH, 2.5, .3)), (.1, .4, tear(d * .9, 1900)), (d * .2, .5, creak(d * .7, 260, 14, 60)))),
 "p03": dict(b=lambda: mix((0, 1, hit("xuong", 420 * u(.85, 1.2), .12)), (.045, .7, hit("xuong", 560 * u(.85, 1.2), .1)), (0, .5, boom(75, .16)), (.02, .4, hit("bun", 160, .15))), v=swing(.34, 560, .9, lambda: (.18, .8, hit("xuong", 260, .25))), d=stir((0, 1, lambda: creak(.45, 210, 45, 110, "da")), (.05, .5, lambda: chain(.35, 5, 1500)), (0, .5, lambda: clicks(8, .4, 900))),
             g=lambda d, p: mix((0, .8, cry(d, [64 * p, 88 * p, 58 * p], 1.8, .9, .6, OH, 0, .4)), (0, .8, clicks(int(22 * d), d, 700 * p)), (.1, .6, bubbles(d, int(20 * d), 420)))),
 "p04": dict(b=step("dat", 110, 55, lambda: (.02, .5, debris("dat", 300, 5, .15))), v=swing(.36, 520, 1.0, lambda: (.12, .5, tear(.25, 800))), d=stir((0, .8, lambda: tear(.4, 1100)), (0, .6, lambda: cry(.4, [80, 95, 70], 1.6, .8, 1.2, OH)), (.1, .4, lambda: glass(4, .3, 1500))),
             g=lambda d, p: mix((0, 1, cry(d, [70 * p, 128 * p, 116 * p, 60 * p], 1.7, .85, .7, AH, 0, .5)), (0, .5, cry(.25, [60, 74], 1.8, .9, 1.6, OH)), (d * .4, .3, debris("dat", 260, int(10 * d), d * .5)))),
 "p05": dict(b=step("da", 230, 64, lambda: (.04, .35, dark(bell(420, .5, .8), 900))), v=swing(.5, 420, 1.1, lambda: (.2, .5, dark(bell(150, 1.0, .5), 1800))), d=stir((0, .8, lambda: dark(bell(310 * u(.95, 1.05), .9, .6), 1500)), (0, .7, lambda: tear(.5, 2400)), (.05, .4, lambda: creak(.4, 380, 16, 44))),
             g=lambda d, p: mix((0, .8, sweep(d, [500, 1100 * p, 400], .7, arch(d, .4, .7))), (0, .6, voice(d, [62 * p, 70 * p, 52 * p], OH(1.6), .3, 1.6) * arch(d, .4, .7)), (d * .25, .9, dark(bell(98 * p, d, .4), 1600)))),
 "p06": dict(b=step("go", 150, 60, lambda: (.02, .5, water(.3, .6))), v=swing(.5, 460, 1.1, lambda: (.15, .6, chain(.35, 6, 1200))), d=stir((0, .9, lambda: creak(.6, 230, 9, 30)), (.0, .5, lambda: sweep(.5, [400, 900, 500], .8)), (.15, .4, lambda: chain(.3, 4, 1400))),
             g=lambda d, p: mix((0, 1, voice(d, [300 * p, 520 * p, 470 * p, 250 * p], OH(.95), .08, .4, 5.0) * arch(d, .4, .7)), (.1, .4, voice(d * .9, [450 * p, 780 * p, 700 * p, 380 * p], OH(.9), 0, .3, 5.4) * arch(d * .9, .4, .7)), (0, .45, creak(d, 180, 7, 24)), (0, .35, water(d, 1.2)))),
 "p07": dict(b=step("sat", 440, 58, lambda: (.02, .6, debris("sat", 900, 4, .15, 0, 1.3))), v=swing(.36, 760, .9, lambda: (.14, .4, hit("thep", 1500 * u(.8, 1.3), .5))), d=stir((0, 1, lambda: debris("sat", 800, 11, .45, 0, 1.6)), (.05, .5, lambda: debris("thep", 1700, 4, .3, 0, 1.3))),
             g=lambda d, p: mix(*[(.03 * i, .7, dark(cry(d, [q * p, q * 1.5 * p, q * 1.3 * p, q * .8 * p], 1.3, .4, .5, OH), 2200)) for i, q in enumerate((62, 83, 104))], (0, .6, debris("sat", 520, int(10 * d), d * .8, 0, 1.5)))),
 "p08": dict(b=step("dat", 70, 34, lambda: (0, .5, tear(.25, 1600)), 1.0), v=swing(.6, 280, 1.3), d=stir((0, .8, lambda: creak(.55, 260, 10, 32)), (.05, .55, lambda: drum(70, .5)), (0, .5, lambda: tear(.45, 900))),
             g=lambda d, p: mix((0, 1, voice(d, [210 * p, 420 * p, 470 * p, 300 * p], [(500, 120), (1050, 200), (2100, 300)], .5, .3, 0, .3) * arch(d, .3, .5)), (0, .8, cry(d, [42 * p, 60 * p, 50 * p], 3.0, .7, .4, OH, 0, .4)))),
 "p09": dict(b=lambda: mix(*[(i * u(.025, .045), u(.5, 1), hit("xuong", 620 * u(.8, 1.4), .09)) for i in range(5)], (0, .4, boom(80, .15)), (.02, .25, crackle(.25, 40))), v=swing(.5, 420, 1.1, lambda: (.0, .5, clicks(12, .4, 1100))), d=stir((0, 1, lambda: clicks(22, .55, 1000)), (0, .6, lambda: flame(.55))),
             g=lambda d, p: mix((0, .9, screech(d, 900 * p)), (0, .8, clicks(int(34 * d), d, 1300)), (0, .7, cry(d, [58 * p, 92 * p, 60 * p], 1.9, .95, .6, EH, 0, .5)), (.1, .5, flame(d, .2)))),
 "p10": dict(b=step("bang", 1250, 95, lambda: (0, .6, hit("da", 420, .15)), .45), v=swing(.26, 1300, .7, lambda: (.08, .5, hit("thep", 2300, .6))), d=stir((0, 1, lambda: glass(8, .4, 2700)), (0, .4, lambda: tear(.3, 1300))),
             g=lambda d, p: room(mix((0, 1, back(cry(d, [105 * p, 150 * p, 135 * p, 118 * p], 1.05, .35, .4, AH, 0, .1))), (.05, .5, cry(d, [108 * p, 146 * p, 140 * p, 100 * p], 1.0, .3, .4, AH)), (0, .4, glass(int(10 * d), d, 2500))), 1.0, .5)),
 "ta_soi": dict(b=step("dat", 190, 88, lambda: (.0, .5, hit("xuong", 1300, .06)), .5), v=swing(.28, 900, .8, lambda: (.1, .6, hit("xuong", 900, .1))), d=stir((0, .8, lambda: chain(.35, 5, 2200)), (.05, .5, lambda: bell(1300 * u(.96, 1.04), .6)), (0, .4, lambda: tear(.3, 1500))),
                g=lambda d, p: mix((0, 1, cry(d, [90 * p, 120 * p, 110 * p, 80 * p], 1.35, .95, .5, AH, 0, .5)), (0, .5, cry(d, [180 * p, 260 * p, 230 * p], 1.1, .9, .6, EH)))),
 "ta_linh_xuong": dict(b=step("xuong", 460, 78, lambda: (.03, .5, clicks(3, .1, 900)), .5), v=swing(.34, 820, .9, lambda: (.05, .5, clicks(5, .25, 800))), d=stir((0, 1, lambda: clicks(18, .5, 620)), (.05, .3, lambda: tear(.35, 2800))),
                       g=lambda d, p: mix((0, 1, clicks(int(30 * d), d, 520 * p)), (0, .8, voice(d, [84 * p, 130 * p, 76 * p], AH(1.2), .9, 1.3) * arch(d, .3, .6)))),
 "ta_nhen_dem": dict(b=lambda: mix(*[(i * u(.03, .05), u(.5, 1), hit("xuong", 1200 * u(.8, 1.4), .06)) for i in range(4)], (0, .3, boom(95, .1))), v=swing(.26, 1100, .8, lambda: (.08, .6, clicks(3, .1, 1500))), d=stir((0, 1, lambda: clicks(16, .4, 1900)), (0, .5, lambda: tear(.4, 3400))),
                     g=lambda d, p: mix((0, 1, clicks(int(40 * d), d, 2100 * p)), (0, .9, hiss(d, 5200)), (.05, .6, screech(d * .8, 1700 * p)))),
 "ta_hon_lanh": dict(b=lambda: sweep(.5, [400, 900, 450], .8), v=swing(.45, 700, .9, lambda: (0, .5, wail(.4, [420, 520, 380]))), d=stir((0, 1, lambda: sweep(.6, [700, 1500, 800], .7)), (.1, .5, lambda: debris("bang", 1500, 3, .3)), (.1, .3, lambda: bubbles(.35, 4, 600))),
                     g=lambda d, p: room(mix((0, 1, wail(d, [330 * p, 560 * p, 470 * p, 280 * p])), (.08, .6, wail(d, [336 * p, 600 * p, 480 * p, 270 * p], .8)), (0, .5, sweep(d, [500, 1400, 600], .6))), 1.3, .6)),
 "ta_qua_sat": dict(b=lambda: flap(1, 230, .1, .32), v=swing(.34, 760, .9, lambda: (.1, .6, debris("sat", 1500, 4, .2, 0, 1.3))), d=stir((0, .9, lambda: flap(2, 330, .13)), (.05, .7, lambda: debris("sat", 1800, 6, .3, 0, 1.3))),
                    g=lambda d, p: mix((0, 1, caw(min(d, .6), 300 * p)), (min(d, .6) * .75, .8, caw(min(d, .5), 270 * p)), (0, .5, creak(d, 900, 60, 140, "sat")))),
 "ta_coc_dam": dict(b=step("bun", 140, 56, lambda: (.0, .8, hit("bun", 220, .25, .6))), v=swing(.36, 500, 1.0, lambda: (.12, .7, hit("bun", 260, .25))), d=stir((0, .8, lambda: bubbles(.5, 8, 380)), (.05, .6, lambda: bell(760 * u(.96, 1.04), .7, .3)), (0, .4, lambda: debris("xu", 2300, 5, .3))),
                    g=lambda d, p: mix((0, 1, voice(d, [52 * p, 74 * p, 66 * p, 46 * p], OH(1.7), .9, .2, 0, .5) * arch(d, .25, .5) * (.4 + .6 * (np.sin(2 * np.pi * 13 * tt(d)) > -.2))), (.05, .5, bubbles(d, int(16 * d), 330)))),
 "ta_doi_do": dict(b=lambda: flap(1, 180, .1, .28), v=swing(.32, 680, 1.0, lambda: (0, .6, flap(1, 300, .1, .25))), d=stir((0, 1, lambda: flap(3, 260, .1)), (.05, .4, lambda: chain(.3, 4, 2300))),
                   g=lambda d, p: mix((0, 1, screech(d, 1700 * p)), (0, .7, cry(d, [120 * p, 200 * p, 110 * p], 1.2, .95, .7, EH)), (0, .4, flap(int(7 * d) + 1, 260, .11)))),
 "ta_dom_lua": dict(b=lambda: flame(.4, .1), v=swing(.4, 600, 1.0, lambda: (0, .9, flame(.4, .1))), d=stir((0, 1, lambda: flame(.55, .1)), (.1, .4, lambda: clicks(5, .3, 700))),
                    g=lambda d, p: mix((0, 1, flame(d, .15)), (0, .8, cry(d, [70 * p, 140 * p, 90 * p], 1.5, .95, 1.0, AH, 0, .4)), (.05, .4, hiss(d, 4200)))),
 "ta_linh_khien": dict(b=step("sat", 360, 62, lambda: (.03, .5, chain(.15, 3, 1900))), v=swing(.42, 520, 1.0, lambda: (.14, .5, hit("sat", 420, .4))), d=stir((0, 1, lambda: debris("sat", 560, 8, .4, 0, 1.5)), (.05, .4, lambda: creak(.4, 420, 20, 60))),
                       g=lambda d, p: mix((0, 1, dark(cry(d, [84 * p, 120 * p, 104 * p, 76 * p], 1.25, .7, .5, OH, 0, .3), 2400)), (0, .5, debris("sat", 480, int(6 * d) + 1, d * .6, 0, 1.4)))),
 "ta_cung_gai": dict(b=step("go", 280, 80, lambda: (.0, .7, tear(.2, 1700)), .5), v=swing(.32, 820, .9, lambda: (0, .5, creak(.25, 520, 30, 90))), d=stir((0, 1, lambda: creak(.5, 420, 14, 50)), (0, .7, lambda: tear(.45, 2400))),
                     g=lambda d, p: mix((0, 1, creak(d, 330 * p, 12, 70)), (0, .8, voice(d, [95 * p, 160 * p, 100 * p], EH(1.2), .8, 1.1) * arch(d, .3, .6)), (0, .5, tear(d, 2000)))),
 "ta_tu_si_suong": dict(b=step("da", 300, 76, lambda: (0, .6, sweep(.22, [900, 1600, 900], .8)), .45), v=swing(.4, 640, .9, lambda: (.15, .45, bell(620, .9, .2))), d=stir((0, .8, lambda: tear(.4, 1500)), (.05, .7, lambda: bell(540 * u(.97, 1.03), .9, .3)), (0, .4, lambda: creak(.4, 360, 14, 40))),
                        g=lambda d, p: room(mix((0, 1, cry(d, [86 * p, 104 * p, 92 * p, 78 * p], 1.15, .2, .5, OH, 4.0, .1)), (0, .5, choir(d, 86 * p))), 1.2, .5)),
 "ta_ky_si": dict(b=step("go", 380, 72, lambda: (.03, .4, chain(.12, 2, 1900))), v=swing(.42, 600, 1.0, lambda: (.1, .4, chain(.25, 4, 1800))), d=stir((0, 1, lambda: debris("sat", 700, 7, .4, 0, 1.4)), (.1, .4, lambda: creak(.35, 300, 16, 44))),
                  g=lambda d, p: mix((0, .8, dark(cry(d, [74 * p, 106 * p, 92 * p, 64 * p], 1.4, .7, .5, OH, 0, .4), 2400)), (.05, .7, voice(d * .9, [360 * p, 620 * p, 480 * p, 300 * p], [(900, 200), (1700, 260), (2900, 350)], .7, .5) * arch(d * .9, .2, .6)))),
}
FALL = {"01": lambda: debris("da", 300, 16, 1.4), "02": lambda: mix((0, 1, creak(1.6, 140, 6, 40)), (.4, .8, water(1.6, 1.6))), "03": lambda: debris("da", 220, 34, 1.9), "04": lambda: mix((0, 1, water(1.4, 1.5)), (.2, .5, clicks(24, 1.2, 1100))), "05": lambda: bell(110, 2.6), "06": lambda: glass(40, 1.8, 1300), "07": lambda: mix((0, 1, debris("sat", 240, 16, 1.3, 0, 1.6)), (.4, .6, hiss(1.5, 4800))), "08": lambda: mix((0, 1, crows(8, 1.4)), (0, .8, flap(12, 420, .11))), "09": lambda: mix((0, 1, flame(2.0)), (.1, .6, debris("da", 260, 16, 1.4))),
        "10": lambda: mix((0, 1, hit("thep", 900, 1.2)), (.35, .7, hit("thep", 960, 1.0)), (.6, .5, hit("thep", 1010, .8)), (.78, .4, creak(.8, 1200, 30, 70, "thep"))), "11": lambda: mix((0, 1, hit("sat", 95, 1.4)), (.15, .7, debris("xu", 1900, 26, 1.2)), (.1, .6, chain(1.2, 20, 1300))), "p01": lambda: mix((0, 1, tear(1.0, 2200)), (.1, .6, crows(4, .9))), "p02": lambda: mix((0, 1, creak(1.2, 130, 8, 70)), (.9, 1, hit("go", 80, .8))), "p03": lambda: mix((0, 1, debris("da", 260, 12, 1.0)), (.2, .5, clicks(20, .9, 600))), "p04": lambda: mix((0, 1, debris("dat", 200, 20, 1.2)), (.5, .6, glass(8, .5, 1300))), "p05": lambda: mix((0, 1, bell(130, 2.6)), (.3, .5, bell(174, 2.0)), (.55, .4, bell(233, 1.8))), "p06": lambda: mix((0, 1, creak(1.4, 150, 7, 36)), (.5, .9, water(1.5, 1.5))), "p07": lambda: debris("sat", 420, 44, 1.8, 0, 1.9), "p08": lambda: mix((.3, 1, drum(38, 1.4)), (.3, .6, tear(1.0, 1200))), "p09": lambda: mix((0, 1, clicks(60, 1.6, 700)), (.2, .7, hiss(1.6, 4200))), "p10": lambda: glass(60, 1.8, 2100),
        "ta_soi": lambda: chain(.7, 10, 2000), "ta_linh_xuong": lambda: clicks(46, 1.1, 520), "ta_nhen_dem": lambda: clicks(34, 1.1, 1500), "ta_hon_lanh": lambda: water(1.0, 1.0), "ta_qua_sat": lambda: debris("sat", 1100, 20, .9, 0, 1.5), "ta_coc_dam": lambda: mix((0, 1, hit("bun", 120, .5, .6)), (.1, .6, bubbles(.9, 16, 330))), "ta_doi_do": lambda: flap(7, 250, .12), "ta_dom_lua": lambda: hiss(1.3, 4600), "ta_linh_khien": lambda: debris("sat", 380, 22, 1.1, 0, 1.6), "ta_cung_gai": lambda: debris("go", 260, 20, 1.0), "ta_tu_si_suong": lambda: bell(420, 1.6, .2), "ta_ky_si": lambda: debris("sat", 480, 22, 1.1, 0, 1.6)}
SLIDE = {"p04": lambda: mix((0, 1, rumble(1.6, 75)), (0, .8, tear(1.6, 420)), (0, .5, debris("dat", 240, 26, 1.4)))}

# ---------------------------------------------------------------- the skills: what they are, not only of which element
def many(n, gap, f, less=.0): return sum_([(i * gap, 1 - less * i, f(i)) for i in range(n)])
def thud(f=48, d=.9): return boom(f, d)
C = {
 # 1 the stag
 "thorns": lambda: mix((0, 1, tear(.9, 900)), (0, .8, creak(1.1, 260, 20, 90)), (.05, .7, many(4, .16, lambda i: hit("go", 300 + 60 * i, .3)))), "bound": lambda: mix((0, 1, thud(44)), (0, .8, whoosh(.5, 420, 1.2)), (.04, .6, debris("dat", 240, 18, .8)), (.0, .5, creak(.6, 340, 20, 60))),
 "thicket": lambda: mix((0, 1, creak(1.6, 220, 14, 80)), (.1, .8, tear(1.3, 1600)), (1.1, .9, hit("go", 140, .6))), "roots": lambda: mix((0, .8, rumble(1.2, 60)), (.05, 1, many(6, .15, lambda i: mix((0, 1, hit("go", 200 + 30 * i, .25)), (0, .8, tear(.16, 1000)))))),
 "graves": lambda: mix((0, 1, creak(1.1, 170, 40, 110, "da")), (.1, .8, many(4, .2, lambda i: hit("da", 150 + 25 * i, .4))), (.2, .4, wail(1.3, [240, 330, 260]))), "antlers": lambda: mix((0, 1, many(5, .07, lambda i: hit("xuong", 330 + 70 * i, .25))), (0, .8, whoosh(.45, 520, 1.1)), (.1, .6, creak(.6, 420, 20, 70))),
 "spring": lambda: mix((0, .7, choir(2.2, 220, False, False)), (0, 1, tear(1.5, 3200)), (.1, .7, many(7, .14, lambda i: hit("go", 520 * 1.122 ** i, .3))), (.0, .6, thud(60, .7))), "hunt": lambda: mix((0, 1, many(9, .105, lambda i: step("go", 230, 66)())), (.1, .7, mix((0, 1, voice(1.3, [233, 233, 311, 311], [(500, 100), (1000, 140), (2000, 200)], .15, .1) * arch(1.3, .1, .3)))), (.3, .4, cry(.9, [140, 230, 150], 1.3, .8))),
 # 2 the ferryman
 "tide": lambda: mix((0, 1, water(1.9, 1.8)), (0, .8, rumble(1.6, 55)), (.05, .5, sweep(1.6, [900, 350, 180], .9))), "souls": lambda: mix((0, 1, wail(1.8, [300, 470, 380, 260])), (.15, .8, wail(1.6, [220, 340, 200])), (0, .7, creak(1.6, 170, 7, 28)), (.1, .4, water(1.4))),
 "eddy": lambda: mix((0, 1, sweep(1.9, [300, 700, 300, 800, 300, 900, 250], .8, arch(1.9, .5, .7))), (0, .7, bubbles(1.7, 34, 380)), (0, .5, rumble(1.7, 60))), "lanterns": lambda: mix((0, 1, many(5, .2, lambda i: bell(880 * [1, 1.189, 1.498, 1.782, 2][i], 1.1))), (0, .5, wail(1.6, [350, 420, 330])), (.05, .4, flame(.8))),
 "undertow": lambda: mix((0, 1, back(water(1.3, 1.6))), (0, .8, rumble(1.6, 45)), (1.2, .8, thud(42, .7)), (.3, .5, bubbles(1.2, 18, 240))), "fares": lambda: mix((0, 1, debris("xu", 2100, 30, 1.0)), (0, .7, many(3, .2, lambda i: hit("xu", 2400 + 300 * i, .5))), (.1, .5, voice(.9, [88, 74], AH(1.4), .5, .5) * arch(.9))),
 "faces": lambda: mix(*[(i * .28, 1, voice(.7, [q, q * 1.3, q * .8], AH(k), .3, .5) * arch(.7, .2, .7)) for i, (q, k) in enumerate([(110, 1.2), (240, .95), (330, .8)])], (0, .5, water(1.2))), "fog": lambda: mix((0, 1, sweep(2.0, [300, 700, 350], .9)), (.1, .8, bell(196, 2.0, .3)), (0, .5, wail(1.8, [180, 210, 170]))),
 # 3 the stone knight
 "siege": lambda: room(mix((0, 1, thud(38, 1.3)), (0, .9, hit("sat", 120, .9)), (.05, .7, chain(.8, 14, 1200)), (.08, .7, debris("da", 230, 26, 1.1))), 1.2), "quake": lambda: mix((0, 1, thud(34, 1.4)), (0, .9, rumble(1.7, 55)), (.05, .8, debris("da", 260, 34, 1.4))),
 "pillars": lambda: mix((0, 1, many(4, .19, lambda i: mix((0, 1, thud(52, .5)), (0, .8, hit("da", 170 + 30 * i, .4))))), (0, .5, creak(1.0, 170, 50, 120, "da"))), "watch": lambda: room(mix((0, 1, bell(147, 2.0)), (.1, .6, many(4, .16, lambda i: hit("sat", 380, .3))))),
 "order": lambda: mix((0, .9, creak(1.4, 200, 40, 90, "da")), (.1, 1, many(5, .24, lambda i: hit("da", 190 * 1.12 ** i, .4)))), "walls": lambda: mix((0, 1, creak(1.5, 130, 30, 80, "da")), (0, .7, rumble(1.5, 60)), (1.25, 1, thud(40, .8)), (1.25, .8, hit("da", 130, .5))),
 "ruin": lambda: mix((0, 1, debris("da", 200, 60, 1.9)), (0, .8, many(3, .3, lambda i: thud(46 - 4 * i, .7))), (0, .6, rumble(1.9, 50))), "candles": lambda: room(mix((0, 1, many(9, .11, lambda i: sweep(.12, [3000, 900], .7, env(.12)))), (1.05, 1, mix((0, 1, drum(46, .5)), (.22, .7, drum(42, .5)))), (0, .3, choir(1.8, 98)))),
 # 4 the serpent
 "venom": lambda: mix((0, 1, hiss(1.2, 4200)), (0, .9, many(5, .16, lambda i: hit("bun", 240 + 40 * i, .3))), (.1, .7, bubbles(1.3, 28, 520))), "coil": lambda: mix((0, 1, clicks(46, 1.5, 1300)), (0, .8, sweep(1.6, [500, 1200, 500, 1200, 500], .7)), (0, .7, creak(1.5, 160, 10, 60, "thit"))),
 "tail": lambda: mix((0, 1, whoosh(.7, 260, 1.4)), (.3, 1, thud(44, .8)), (.32, .9, water(1.1, 1.4))), "eggs": lambda: mix((0, 1, many(5, .17, lambda i: mix((0, 1, hit("xuong", 900 + 120 * i, .12)), (.02, .9, hit("bun", 380, .25))))), (.2, .6, hiss(1.0, 6000))),
 "flood": lambda: mix((0, 1, water(1.9, 1.5)), (0, .9, bubbles(1.8, 60, 300)), (.1, .5, hiss(1.5, 3600))), "fangs": lambda: mix((0, 1, hit("xuong", 300, .3)), (.02, .9, hit("xuong", 410, .25)), (0, .8, hiss(.7, 4600)), (0, .8, thud(58, .4))),
 "spawn": lambda: mix(*[(u(0, .8), u(.5, 1), hiss(u(.3, .6), u(5000, 8000))) for _ in range(7)], (0, .7, clicks(24, 1.2, 2300))), "hymn": lambda: room(mix((0, 1, choir(2.2, 82)), (0, .8, bell(104, 2.2, .4)), (.1, .4, bubbles(1.8, 16, 260))), 1.6, .5),
 # 5 the red abbot
 "cross": lambda: room(mix((0, 1, thud(48)), (0, .7, bell(165, 1.8)), (0, .7, tear(.4, 1300)), (.1, .5, choir(1.6, 110)))), "bells": lambda: room(mix((0, 1, bell(131, 2.4)), (.3, .9, bell(156, 2.2)), (.6, .8, bell(117, 2.2)))),
 "choir": lambda: room(mix((0, 1, choir(1.0, 131)), (1.15, .9, choir(.8, 123)), (0, .5, thud(60, .5))), 1.6, .6), "confess": lambda: room(mix(*[(u(0, 1.0), u(.4, 1), sweep(u(.15, .4), [1800, u(2500, 4500), 2000], .5)) for _ in range(12)], (.0, .8, thud(52, .6)), (.9, .7, bell(98, 1.4, .4)))),
 "pages": lambda: mix((0, 1, many(8, .11, lambda i: tear(.14, 2600 + 150 * i))), (0, .8, flame(1.4))), "wax": lambda: mix((0, 1, many(4, .22, lambda i: hit("bun", 200, .3, .8))), (0, .7, hiss(1.0, 3000)), (.0, .6, dark(bell(147, 1.2, .8), 700))),
 "tithe": lambda: mix((0, 1, many(3, .28, lambda i: mix((0, 1, drum(50, .35)), (.13, .6, drum(44, .3))))), (0, .8, tear(.5, 1500)), (.1, .6, back(sweep(1.0, [300, 1400], .7, arch(1.0))))), "doom": lambda: room(mix((0, 1, bell(73, 2.8)), (0, .9, thud(36, 1.4)), (.1, .8, choir(2.2, 73)))),
 # 6 the queen of frost
 "crystal": lambda: mix((0, 1, glass(36, 1.0, 1500)), (0, .8, hit("bang", 520, .7)), (.05, .5, thud(70, .4))), "blizzard": lambda: mix((0, 1, sweep(2.1, [700, 1700, 900, 2100, 700], .7, arch(2.1, .3, .6))), (0, .6, sweep(2.1, [200, 420, 260], .6, arch(2.1, .4, .6))), (0, .4, glass(20, 1.8, 3000))),
 "mirrors": lambda: mix((0, 1, many(6, .12, lambda i: hit("bang", 900 * 1.122 ** i, .8))), (.75, .9, glass(26, .7, 2200))), "shelter": lambda: mix((0, 1, sweep(1.9, [350, 1300, 500], .9)), (.0, .8, voice(1.6, [330, 290, 250], AH(.9), 0, 1.6) * arch(1.6, .3, .7)), (.2, .5, glass(14, 1.4, 2600))),
 "skates": lambda: mix(*[(i * .24, 1, sweep(.3, [2200, 5200, 3000], .4, arch(.3, .3, 1.0))) for i in range(4)], (0, .5, glass(14, 1.0, 3200))), "hailstorm": lambda: mix((0, 1, debris("bang", 800, 60, 1.5)), (0, .7, debris("da", 700, 26, 1.4)), (0, .4, sweep(1.6, [600, 1200, 600], .8))),
 "lattice": lambda: mix((0, 1, creak(1.2, 1500, 40, 160, "bang")), (.1, .8, many(4, .2, lambda i: hit("bang", 1100 + 180 * i, .5)))), "plates": lambda: mix(*[(i * .1, 1 - .03 * i, hit("bang", 420 * 1.06 ** (i * (1 if i % 2 else 2)), .5)) for i in range(12)], (0, .6, thud(62, .5)), (.2, .5, tear(.9, 3200))),
 # 7 the smith of thunder
 "forge": lambda: room(mix((0, 1, hit("sat", 210, 1.4)), (0, .9, thud(44, 1.0)), (.02, .8, zap(.9, 85)), (0, .5, hit("thep", 880, 1.4)))), "bolt": lambda: mix((0, 1, zap(.8, 90)), (.24, .8, zap(.8, 110)), (0, .8, thud(50, .7)), (.05, .6, rumble(1.6, 70))),
 "beats": lambda: many(3, .3, lambda i: mix((0, 1, hit("sat", 260, .9)), (0, .7, thud(56, .4)))), "wheel": lambda: mix((0, 1, creak(1.4, 300, 20, 80, "sat")), (0, .9, zap(1.4, 60)), (0, .7, sweep(1.4, [300, 600, 300, 600, 300], .6))),
 "chain": lambda: mix((0, 1, chain(1.1, 26, 1100)), (0, .8, zap(1.0, 100)), (.0, .6, hit("sat", 180, .7))), "bellows": lambda: mix((0, 1, sweep(.8, [250, 700, 300], .9)), (.55, 1, flame(1.2)), (.6, .6, thud(50, .6)), (0, .4, creak(.7, 260, 10, 30))),
 "sword": lambda: room(mix((0, 1, hit("thep", 620, 1.7)), (0, .8, hit("sat", 330, .7)), (.0, .7, whoosh(.4, 700)), (.05, .7, debris("thep", 1300, 10, .8)))), "skyfall": lambda: mix((0, 1, zap(.6, 80)), (.18, .9, zap(.6, 95)), (.36, .9, zap(.7, 75)), (0, 1, thud(38, 1.2)), (.1, .9, rumble(1.9, 60))),
 # 8 the knight of crows
 "flight": lambda: mix((0, 1, flap(12, 480, .06)), (0, .9, whoosh(.8, 520, 1.2)), (.05, .8, crows(6, .8))), "talons": lambda: mix((0, 1, many(3, .13, lambda i: mix((0, 1, tear(.18, 1900)), (0, .7, whoosh(.2, 1100))))), (.1, .5, caw(.4, 460))),
 "murder": lambda: mix((0, 1, crows(16, 1.4)), (0, .8, flap(18, 520, .08))), "return": lambda: mix((0, 1, back(whoosh(.7, 900))), (.5, .9, many(6, .06, lambda i: hit("thep", 1700 + 130 * i, .25))), (0, .5, flap(4, 620, .12))),
 "shades": lambda: mix((0, 1, back(sweep(.7, [250, 900], .8, arch(.7, .8)))), (.6, 1, many(3, .17, lambda i: whoosh(.3, 500 + 160 * i))), (.1, .6, dark(cry(1.0, [80, 100, 70], 1.4, .4, 1.0, OH), 1500))), "blades": lambda: mix((0, 1, whoosh(.45, 950, .8)), (.2, 1, whoosh(.45, 700, .8)), (.12, .7, hit("thep", 1500, .9)), (.32, .7, hit("thep", 1250, .9))),
 "nest": lambda: mix((0, 1, flap(16, 430, .09)), (0, .9, many(6, .13, lambda i: hit("go", 420 + 40 * i, .15))), (.2, .7, crows(9, 1.2))), "wake": lambda: room(mix((0, 1, bell(110, 2.2, .3)), (.15, .8, crows(7, 1.5)), (0, .6, choir(1.8, 82)))),
 # 9 the dragon
 "breath": lambda: mix((0, 1, flame(2.1, .12)), (0, .8, sweep(2.0, [180, 420, 220], .8, arch(2.0, .2, .6))), (0, .6, cry(1.5, [70, 90, 60], 2.8, .8, .6))), "meteor": lambda: mix((0, 1, thud(36, 1.2)), (0, .9, flame(1.6)), (.03, .8, debris("da", 230, 26, 1.2)), (.25, .7, thud(44, .8)), (.5, .6, thud(40, .8))),
 "wings": lambda: mix((0, 1, flap(2, 120, .55, .7)), (.05, .9, sweep(1.4, [200, 600, 250], 1.0)), (.2, .7, flame(1.2, .2))), "scales": lambda: mix((0, 1, many(9, .1, lambda i: hit("da", 420 * 1.08 ** i, .25))), (0, .8, flame(1.2)), (0, .5, clicks(18, 1.0, 900))),
 "vents": lambda: mix((0, 1, many(4, .24, lambda i: mix((0, 1, sweep(.45, [300, 1600, 500], .9, env(.45, .02))), (0, .8, flame(.45))))), (0, .8, rumble(1.6, 60))), "square": lambda: mix((0, 1, sweep(1.6, [400, 900, 350], .8)), (.05, .8, flap(3, 150, .4, .5)), (.3, .9, flame(1.4))),
 "cinder": lambda: mix((0, 1, crackle(1.8, 90)), (0, .9, rumble(1.7, 50)), (0, .8, creak(1.4, 200, 30, 80, "da")), (0, .6, flame(1.7, .3))), "last": lambda: mix((0, 1, cry(2.0, [60, 105, 90, 45], 3.0, .9, .5)), (.1, 1, flame(2.2, .15)), (0, .8, thud(32, 1.6))),
 # 10 the king
 "throne": lambda: room(mix((0, 1, thud(40, 1.3)), (0, .9, bell(98, 2.4)), (.05, .7, choir(2.0, 98)), (0, .5, hit("thep", 740, 1.2))), 1.6, .4), "eclipse": lambda: room(mix((0, 1, back(sweep(1.0, [150, 900], .9, arch(1.0, .85)))), (.85, 1, thud(31, 1.7)), (.9, .7, choir(1.7, 65)), (.85, .5, bell(65, 1.8, .5))), 1.6, .4),
 "vua-attack3": lambda: mix((0, 1, whoosh(.5, 460, 1.1)), (.18, .5, hit("thep", 1100, .9)), (.1, .6, flame(.7))), "vua-tram": lambda: mix((0, 1, whoosh(.42, 560, 1.1)), (.14, .7, hit("sat", 420, .5)), (.1, .8, flame(.9)), (.15, .6, thud(54, .4))),
 "vua-dam": lambda: mix((0, 1, sweep(.5, [300, 2600], .6, arch(.5, .7))), (.05, .8, hit("thep", 1350, 1.2)), (.08, .8, thud(56, .6)), (.05, .6, sweep(.9, [2600, 700], .7, env(.9)))), "vua-tan": lambda: mix((0, 1, back(sweep(.9, [200, 1300], .8, arch(.9, .85)))), (.0, .6, wail(.8, [260, 180, 90]))),
 "vua-hien": lambda: mix((0, 1, sweep(.8, [1500, 250], .9, env(.8, .01))), (.0, .9, whoosh(.4, 520)), (.05, .8, thud(46, .7)), (.1, .4, wail(.8, [120, 260, 200]))), "vua-goi": lambda: room(mix((0, 1, choir(1.5, 87)), (0, .8, wail(1.4, [200, 300, 220])), (0, .7, rumble(1.3, 50)))),
 "vua-mo": lambda: mix((0, 1, hit("thep", 980 * u(.95, 1.05), 1.1)), (0, .8, hit("da", 210, .35)), (0, .6, tear(.3, 900))), "vua-ve": lambda: mix((0, 1, many(4, .07, lambda i: hit("thep", 1100 + 170 * i, .7))), (0, .9, whoosh(.6, 900)), (.2, .5, wail(.9, [380, 260]))),
 "vua-tuoc": lambda: mix((0, 1, back(sweep(1.1, [300, 1500], .9, arch(1.1, .8)))), (0, .8, back(voice(1.0, [140, 190, 160], AH(1.0), .1, .9) * arch(1.0))), (.95, .6, thud(50, .4))), "vua-doat": lambda: mix((0, 1, tear(.4, 1700)), (0, .9, whoosh(.35, 800)), (.03, .8, thud(58, .5)), (.05, .5, hit("thep", 1500, .6))),
 "vua-vanh": lambda: mix((0, 1, sweep(1.6, [500, 900, 500, 900, 500, 900, 500], .4, arch(1.6, .4, .6))), (0, .9, hit("thep", 660, 1.6)), (0, .7, flame(1.4))), "vua-quy": lambda: room(mix((0, 1, thud(33, 1.4)), (0, .9, hit("sat", 150, .8)), (.02, .8, debris("da", 260, 22, 1.0)), (0, .5, choir(1.4, 55)))),
 "vua-luong": lambda: mix((0, 1, sweep(1.2, [250, 900, 300], .9)), (0, .9, flame(1.2)), (0, .8, debris("da", 300, 20, 1.0)), (0, .6, rumble(1.2, 55))), "vua-bao": lambda: mix((0, 1, whoosh(.32, 760, .9)), (.1, .7, hit("thep", 1250 * u(.9, 1.15), .7)), (.08, .6, flame(.5))),
 "vua-nhay": lambda: mix((0, 1, thud(46, .7)), (0, .9, whoosh(.8, 380, 1.2)), (.03, .6, debris("da", 300, 12, .6))), "vua-rinh": lambda: dark(sweep(.4, [160, 260, 170], .7), 700), "vua-roi": lambda: room(mix((0, 1, thud(29, 1.9)), (0, .9, flame(1.9)), (.02, .8, debris("da", 200, 40, 1.6)), (0, .6, bell(73, 2.0)))),
 "vua-khoa": lambda: room(mix((0, 1, hit("sat", 160, .9)), (.18, .9, hit("sat", 130, .9)), (0, .8, chain(.9, 16, 1200)), (.0, .6, thud(48, .7)))), "vua-xoay": lambda: mix((0, 1, sweep(1.3, [350, 900, 350, 900, 350], .7)), (0, .8, flame(1.3)), (.2, .5, hit("thep", 900, 1.0))),
 "vua-chuong": lambda: room(mix((0, 1, bell(58, 3.0)), (0, .8, bell(87, 2.6)), (0, .8, thud(30, 1.5))), 1.8, .5), "vua-day": lambda: room(mix((0, 1, thud(30, 1.8)), (0, .9, flame(2.2, .2)), (.1, .8, choir(2.2, 73)), (.05, .6, cry(1.8, [60, 95, 70], 1.6, .6, .4, OH)))),
 # 11 the gatekeeper
 "bolt_down": lambda: room(mix((0, .8, creak(.5, 240, 40, 90, "sat")), (.42, 1, hit("sat", 110, 1.1)), (.42, .9, thud(42, .8)))), "unlock": lambda: room(mix((0, 1, many(4, .12, lambda i: hit("sat", 700 + 90 * i, .2))), (.5, 1, hit("sat", 170, .7)), (.52, .9, rumble(1.3, 50)), (.55, .7, debris("da", 260, 20, 1.0)))),
 "knock": lambda: room(mix((0, 1, thud(56, .4)), (0, 1, hit("go", 120, .5)), (0, .5, hit("sat", 210, .6)))), "mow": lambda: mix((0, 1, whoosh(.8, 340, 1.3)), (.1, .8, chain(.7, 14, 1500)), (.35, .6, tear(.4, 1800))),
 "roll": lambda: room(mix((0, 1, many(5, .2, lambda i: drum(60, .4))), (0, .8, many(3, .33, lambda i: voice(.28, [92, 78], AH(1.4), .4, .5) * arch(.28))), (.3, .5, wail(1.2, [230, 280, 200])))), "open": lambda: room(mix((0, 1, creak(1.7, 190, 10, 55, "sat")), (0, .7, creak(1.7, 420, 14, 70, "go")), (1.3, .9, sweep(.9, [300, 1200, 400], .9)))),
 "shove": lambda: mix((0, 1, sweep(.9, [200, 700, 250], 1.0, env(.9, .03))), (0, 1, thud(46, .7)), (.02, .7, hit("sat", 170, .6))), "lastbell": lambda: room(mix((0, 1, bell(65, 3.0)), (.05, .8, hit("sat", 95, 1.2)), (0, .8, thud(33, 1.3))), 1.8, .5),
 # what a king answers when he is hurt, by his number
 "dap_01": lambda: mix((0, 1, creak(.8, 280, 30, 110)), (0, .9, tear(.7, 1100)), (0, .7, thud(54, .5))), "dap_02": lambda: mix((0, 1, back(water(.8, 1.2))), (.7, 1, water(1.1, 1.4)), (.7, .7, thud(48, .6))), "dap_03": lambda: room(mix((0, 1, hit("sat", 130, .8)), (.1, .9, hit("da", 140, .6)), (0, .9, thud(42, .8)))), "dap_04": lambda: mix((0, 1, hiss(.9, 5000)), (0, .9, many(3, .12, lambda i: hit("bun", 300, .25)))), "dap_05": lambda: room(mix((0, 1, bell(196, 1.4)), (.15, .9, bell(233, 1.4)), (0, .7, tear(.4, 1500)))),
 "dap_06": lambda: mix((0, 1, glass(40, .9, 1700)), (0, .8, hit("bang", 460, .6)), (0, .6, thud(66, .4))), "dap_07": lambda: mix((0, 1, hit("sat", 230, 1.0)), (.02, .9, zap(.7, 95)), (0, .8, thud(50, .6))), "dap_08": lambda: mix((0, 1, back(whoosh(.5, 700))), (.4, .9, flap(6, 500, .07)), (.4, .7, caw(.4))), "dap_09": lambda: mix((0, 1, flame(1.3)), (0, 1, thud(38, .9)), (.05, .7, bubbles(1.0, 18, 160))), "dap_10": lambda: room(mix((0, 1, hit("thep", 820, 1.5)), (0, .9, thud(44, .9)), (0, .6, bell(147, 1.6)))), "dap_11": lambda: room(mix((0, 1, chain(.9, 18, 1200)), (0, 1, hit("sat", 140, .9)), (0, .8, thud(46, .6)))),
 # the side bosses: number, skill
 "phu-1-0": lambda: mix((0, 1, whoosh(.55, 620, 1.0)), (.15, .8, hit("thep", 1700, 1.1)), (.1, .7, tear(.4, 2600))), "phu-1-1": lambda: mix((0, 1, flame(1.6)), (0, .8, tear(.8, 2800))), "phu-1-2": lambda: mix((0, 1, crows(10, 1.2)), (0, .8, flap(12, 480, .08))),
 "phu-2-0": lambda: room(mix((0, 1, many(3, .3, lambda i: hit("go", 170 - 20 * i, .5))), (0, .6, creak(1.2, 160, 8, 30)))), "phu-2-hat": lambda: mix((0, 1, hit("go", 330 * u(.85, 1.2), .3)), (0, .7, hit("dat", 150, .25)), (0, .5, thud(74, .25))), "phu-2-1": lambda: mix((0, 1, tear(1.1, 800)), (0, .9, creak(1.2, 190, 20, 80)), (0, .6, rumble(1.1, 60))), "phu-2-2": lambda: mix((0, 1, whoosh(.55, 340, 1.3)), (.2, .9, hit("go", 130, .6)), (.2, .8, thud(48, .6)), (.1, .6, tear(.5, 2000))),
 "phu-3-0": lambda: mix((0, 1, hit("xuong", 210, .35)), (.03, .9, hit("xuong", 290, .3)), (0, .8, thud(62, .4)), (.02, .6, hit("da", 260, .3))), "phu-3-1": lambda: mix((0, 1, many(7, .1, lambda i: hit("bun", u(180, 340), .25))), (0, .7, bubbles(1.0, 14, 300))), "phu-3-2": lambda: mix((0, 1, many(6, .16, lambda i: mix((0, 1, hit("da", 150, .3)), (0, .8, thud(54, .3))))), (0, .8, rumble(1.2, 60)), (0, .5, creak(1.1, 180, 40, 90, "da"))),
 "phu-4-0": lambda: mix((0, 1, debris("dat", 210, 34, 1.0)), (0, .9, tear(.9, 500)), (0, .7, rumble(1.1, 60))), "phu-4-troi": lambda: mix((0, 1, thud(40, .9)), (0, .9, debris("dat", 230, 28, .9)), (.05, .7, cry(.6, [90, 130, 80], 1.7, .9, .6))), "phu-4-1": lambda: mix((0, 1, thud(38, 1.1)), (.05, .9, debris("da", 260, 30, 1.3)), (0, .7, rumble(1.5, 50))), "phu-4-2": lambda: mix((0, 1, sweep(.9, [500, 1600, 700], .8)), (0, .8, glass(12, .8, 1600)), (0, .8, flame(.9))),
 "phu-5-0": lambda: mix((0, 1, dark(bell(110, 1.4, .3), 2200)), (0, 1, thud(46, .7)), (.02, .6, hit("sat", 260, .5))), "phu-5-1": lambda: mix((0, 1, whoosh(.6, 380, 1.2)), (.25, .9, hit("sat", 200, .8)), (.25, .7, bell(147, 1.4, .3))), "phu-5-2": lambda: mix((0, 1, dark(bell(82, 1.8, .8), 420)), (0, .9, back(sweep(.8, [200, 700], .8, arch(.8, .85)))), (.7, .6, thud(34, .9))),
 "phu-6-0": lambda: mix((0, 1, hit("sat", 130, .9)), (0, .9, chain(1.0, 20, 1100)), (0, .9, thud(48, .6)), (.05, .6, water(.8))), "phu-6-1": lambda: mix((0, 1, water(1.7, 1.7)), (0, .7, rumble(1.4, 55)), (0, .5, voice(1.5, [330, 440, 300], OH(.95), 0, .4, 5) * arch(1.5))), "phu-6-2": lambda: mix((0, 1, sweep(1.6, [250, 700, 250, 800, 250], .8)), (0, .8, bubbles(1.5, 30, 280)), (0, .6, creak(1.4, 160, 7, 26))),
 "phu-7-0": lambda: mix((0, 1, whoosh(.36, 720, .9)), (.1, .9, hit("sat", 380 * u(.8, 1.2), .6)), (.1, .6, hit("thep", 1400, .7))), "phu-7-1": lambda: mix((0, 1, debris("thep", 1100, 18, 1.1, 0, 1.5)), (0, .8, many(5, .13, lambda i: hit("sat", u(350, 700), .35)))), "phu-7-2": lambda: mix((0, 1, sweep(.45, [500, 1800], .6)), (.0, .7, hit("sat", 520, .4))), "phu-7-giao": lambda: mix((0, 1, sweep(.35, [900, 2200, 800], .5)), (.05, .9, hit("thep", 1250 * u(.9, 1.1), .6)), (.06, .8, hit("da", 260, .25))),
 "phu-8-0": lambda: mix((0, 1, drum(44, 1.1)), (0, .8, thud(36, 1.0)), (.02, .4, debris("bang", 1200, 8, .5))), "phu-8-1": lambda: mix((0, 1, many(7, .13, lambda i: thud(42, .3))), (0, .9, tear(1.2, 2200)), (0, .6, rumble(1.3, 50))), "phu-8-2": lambda: mix((0, 1, whoosh(.65, 260, 1.4)), (.25, 1, thud(42, .8)), (.1, .6, voice(.8, [260, 440, 380], [(500, 120), (1050, 200)], .5, .3) * arch(.8, .2, .5))),
 "phu-9-0": lambda: mix((0, 1, flame(1.6)), (0, .9, clicks(50, 1.4, 900)), (0, .6, sweep(1.5, [300, 700, 300], .7))), "phu-9-1": lambda: mix((0, 1, many(4, .13, lambda i: thud(50 + 5 * i, .5))), (0, 1, flame(1.3)), (0, .7, debris("da", 340, 18, .8))), "phu-9-2": lambda: mix((0, 1, sweep(.8, [250, 900, 300], .9)), (0, .9, bubbles(1.1, 18, 150)), (.1, .8, flame(1.2))), "phu-9-nham": lambda: mix((0, 1, thud(48, .7)), (0, .9, bubbles(1.1, 22, 170)), (0, .9, flame(1.2))),
 "phu-10-0": lambda: mix((0, 1, whoosh(.3, 1100, .7)), (.05, .6, glass(8, .5, 2400))), "phu-10-don": lambda: mix((0, 1, whoosh(.28, 1000, .7)), (.08, .8, hit("thep", 1900 * u(.9, 1.1), .7)), (.05, .4, glass(5, .3, 2800))), "phu-10-1": lambda: mix((0, 1, glass(44, 1.3, 1900)), (0, .7, many(5, .1, lambda i: whoosh(.2, 1500)))), "phu-10-2": lambda: mix((0, 1, back(bell(262, 1.2))), (1.12, 1, glass(30, .9, 1700)), (1.12, .8, thud(52, .5))),
}
# the skills of the elites (and of their kin)
M = {"rend": lambda: mix((0, 1, many(2, .1, lambda i: tear(.18, 1700))), (0, .6, whoosh(.25, 900)), (.03, .5, hit("thit", 150, .2))), "rush": lambda: mix((0, 1, whoosh(.5, 700, 1.0)), (.25, .7, thud(70, .3))), "leap": lambda: mix((0, 1, thud(52, .6)), (0, .8, hit("dat", 140, .3)), (.02, .5, debris("dat", 300, 10, .4))), "shield": lambda: mix((0, 1, hit("sat", 300, .7)), (0, .7, thud(62, .4))), "charge": lambda: mix((0, 1, many(4, .09, lambda i: step("dat", 160, 66)())), (.3, .9, hit("sat", 240, .6)), (0, .6, whoosh(.5, 420))), "bash": lambda: mix((0, 1, thud(56, .5)), (0, .9, hit("sat", 220, .5))),
 "double": lambda: many(2, .16, lambda i: mix((0, .8, hit("go", 420, .12)), (.0, 1, sweep(.25, [1500, 3400, 1600], .4)))), "kite": lambda: mix((0, .8, hit("go", 380, .12)), (0, 1, sweep(.35, [1200, 3000, 1300], .4)), (.05, .5, whoosh(.4, 500))), "pierce": lambda: mix((0, 1, sweep(.4, [1600, 5200, 1500], .4)), (0, .9, hit("go", 320, .15)), (.08, .6, hit("thep", 2100, .5))), "fan": lambda: many(4, .035, lambda i: sweep(.25, [1500 + 200 * i, 3600, 1600], .4)), "rain": lambda: mix(*[(u(0, .8), u(.4, 1), mix((0, 1, sweep(.18, [3200, 1400], .4)), (.12, .9, hit("go", u(400, 800), .12)))) for _ in range(14)]),
 "blink": lambda: mix((0, 1, back(sweep(.4, [300, 2000], .7, arch(.4, .85)))), (.36, .9, sweep(.4, [1800, 300], .8, env(.4)))), "drain": lambda: mix((0, 1, back(sweep(.8, [250, 1000], .8, arch(.8, .8)))), (0, .7, many(2, .3, lambda i: drum(52, .3))), (0, .5, wail(.8, [220, 160]))), "chill": lambda: mix((0, 1, sweep(.9, [2600, 1200], .8, env(.9, .03))), (0, .8, glass(14, .7, 2300))), "shade": lambda: mix((0, 1, wail(1.2, [280, 420, 220])), (0, .8, sweep(1.0, [300, 800, 300], .9))),
 "mend": lambda: mix((0, 1, choir(1.3, 196, False)), (0, .7, many(4, .14, lambda i: bell(784 * [1, 1.26, 1.5, 2][i], .8)))), "curse": lambda: mix((0, 1, cry(.9, [96, 82, 70], 1.3, .4, .9, OH)), (0, .8, back(sweep(.7, [200, 800], .9, arch(.7, .8)))), (.6, .6, thud(50, .4))), "thorns": lambda: mix((0, 1, tear(.6, 1100)), (0, .8, many(4, .08, lambda i: hit("go", 320 + 50 * i, .2)))), "wisp": lambda: mix((0, 1, wail(1.2, [440, 560, 400], .8)), (0, .7, flame(1.0)), (0, .5, bell(660, 1.0))),
 "swoop": lambda: mix((0, 1, whoosh(.6, 600, 1.2)), (.2, .7, flap(2, 260, .14))), "talons": lambda: mix((0, 1, many(3, .08, lambda i: tear(.14, 2100))), (0, .6, caw(.3, 420))), "feather": lambda: mix((0, 1, many(7, .05, lambda i: hit("thep", 1800 + 140 * i, .25))), (0, .8, whoosh(.5, 900))), "twice": lambda: many(2, .19, lambda i: mix((0, 1, whoosh(.28, 780)), (.08, .6, hit("xuong", 520, .2)))), "cleave": lambda: mix((0, 1, whoosh(.5, 420, 1.2)), (.18, .8, thud(54, .5)), (.18, .7, hit("sat", 330, .5))), "scythe": lambda: mix((0, 1, whoosh(.65, 520, 1.1)), (.2, .8, hit("thep", 1350, 1.1)), (0, .5, clicks(8, .5, 600))),
 "venom": lambda: mix((0, 1, hit("bun", 260, .35)), (0, .8, hiss(.8, 4600)), (.05, .6, bubbles(.8, 14, 500))), "spit": lambda: mix((0, 1, sweep(.25, [700, 2200], .7)), (.12, .9, hit("bun", 340, .3)), (.12, .5, hiss(.5, 5200))), "mire": lambda: mix((0, 1, hit("bun", 150, .5, .8)), (.05, .9, bubbles(1.1, 24, 260))), "geyser": lambda: mix((0, 1, sweep(1.1, [250, 1700, 700], 1.0, env(1.1, .03))), (0, .8, thud(48, .6)), (.1, .8, bubbles(1.0, 26, 330))),
 "sonic": lambda: mix((0, 1, screech(.7, 1900)), (0, .8, many(4, .1, lambda i: sweep(.12, [900 + 300 * i] * 2, .3, env(.12))))), "hunger": lambda: mix((0, 1, screech(.5, 1300)), (.1, .9, tear(.4, 1500)), (.2, .8, many(3, .17, lambda i: drum(54, .25)))), "lance": lambda: mix((0, 1, sweep(.45, [400, 2400, 700], .6)), (.12, .9, hit("thep", 1150, .9)), (.12, .7, thud(58, .4))), "trample": lambda: mix((0, 1, many(6, .1, lambda i: step("go", 260, 56)())), (.2, .7, voice(.6, [420, 640, 360], [(900, 200), (1700, 260)], .7, .5) * arch(.6)), (0, .6, rumble(.9, 60))),
 "fire": lambda: mix((0, 1, flame(.9)), (0, .7, thud(66, .35))), "spiral": lambda: mix((0, 1, sweep(1.0, [500, 1100, 500, 1100, 500], .6)), (0, .9, flame(1.0))), "ember": lambda: mix((0, 1, crackle(1.0, 80)), (0, .8, flame(.8))), "flare": lambda: mix((0, 1, thud(46, .7)), (0, 1, flame(1.3)), (0, .6, sweep(.9, [2200, 400], .9, env(.9, .01)))),
 "web": lambda: mix((0, 1, sweep(.4, [1200, 3400, 900], .6)), (.15, .8, tear(.3, 3600)), (.2, .5, hit("bun", 420, .2))), "snare": lambda: mix((0, 1, creak(.5, 900, 60, 200)), (.4, .8, hit("go", 620, .15)), (.4, .5, tear(.2, 3300))), "cocoon": lambda: mix((0, 1, tear(1.1, 3300)), (0, .8, creak(1.0, 700, 40, 160)), (.9, .8, hit("bun", 200, .3))), "howl": lambda: mix((0, 1, voice(1.9, [260, 520, 540, 500, 300], OH(1.1), .15, .2, 4.0) * arch(1.9, .25, .5)), (.08, .4, voice(1.8, [200, 400, 410, 390, 230], OH(1.2), .1, .2, 4.4) * arch(1.8, .3, .6))), "bulwark": lambda: room(mix((0, 1, many(3, .13, lambda i: hit("sat", 260 - 30 * i, .7))), (0, .8, thud(48, .6)))) }
C.update({"t_" + k: f for k, f in M.items()})
# what is heard when Cai's blade meets them
HURT = {"thit": lambda: mix((0, 1, hit("thit", 140, .25)), (0, .8, tear(.12, 2400))), "giap": lambda: mix((0, 1, hit("sat", 620 * u(.9, 1.1), .4)), (0, .6, hit("thep", 1800, .3))), "xuong": lambda: mix((0, 1, hit("xuong", 480 * u(.85, 1.2), .15)), (.03, .5, clicks(4, .12, 900))), "da": lambda: mix((0, 1, hit("da", 520 * u(.9, 1.1), .2)), (0, .7, hit("thep", 2300, .2)), (.03, .4, debris("da", 1200, 5, .15))), "linh": lambda: mix((0, 1, sweep(.35, [2600, 900], .7, env(.35, .01))), (0, .5, hit("bang", 1900, .3))), "nang": lambda: mix((0, 1, boom(56, .5)), (0, .8, hit("thit", 110, .3)), (0, .7, hit("xuong", 260, .2)))}

# the elements: how a spell gathers (it is at its top after 1.1 seconds, when it strikes) and how it strikes
def rise(*l): return mix(*[(0, g, np.pad(x, (0, max(0, N(1.1) - len(x))))[:N(1.1)] * np.linspace(.03, 1, N(1.1)) ** 1.7) for g, x in l])
up = lambda lo, hi, wide=.7: sweep(1.12, [lo, (lo * hi) ** .5, hi], wide, np.ones(N(1.12)))
flat = lambda f, *a: f(1.6, *a)[N(.1):]
EL = {"lua": (lambda: rise((1, up(250, 1100, .9)), (.6, crackle(1.1, 60))), lambda: mix((0, 1, thud(50, .8)), (0, 1, flame(1.2)))), "bang": (lambda: rise((1, glass(60, 1.0, 1800)[::-1]), (.5, up(1500, 5000, .5))), lambda: mix((0, 1, hit("bang", 640, .6)), (0, .9, glass(26, .8, 1500)))),
      "set": (lambda: rise((1, band(np.sign(np.sin(2 * np.pi * np.cumsum(line(1.1, [60, 90, 170])) / SR)), 500, 6000) * slow(1.1, 50, .3, 1)), (.6, up(2000, 6000, .5))), lambda: mix((0, 1, zap(.7, 90)), (0, .9, thud(48, .8)))), "doc": (lambda: rise((1, bubbles(.9, 40, 420)), (.5, up(1500, 4000, .5))), lambda: mix((0, 1, hit("bun", 260, .35)), (0, .7, hiss(.8, 4400, .1)), (.05, .6, bubbles(.7, 12, 480)))),
      "bong": (lambda: rise((1, up(180, 900, .7)), (.5, voice(1.1, [70, 80, 110], OH(1.4), .1, 1.5))), lambda: mix((0, 1, thud(44, .8)), (0, .9, sweep(.8, [1200, 220], .9, env(.8, .01))))), "thanh": (lambda: rise((1, choir(2.2, 220, False)[N(.4):]), (.4, up(2500, 7000, .5))), lambda: mix((0, 1, bell(392, 1.5)), (0, .9, thud(52, .8)))),
      "mau": (lambda: rise((1, many(4, .27, lambda i: drum(50, .27))), (.6, up(200, 700, .7))), lambda: mix((0, 1, tear(.35, 1500)), (0, .9, hit("thit", 130, .3)), (0, .6, whoosh(.3, 800)))), "gio": (lambda: rise((1, up(300, 1800, .7))), lambda: sweep(.9, [500, 1500, 450], .9, env(.9, .02))),
      "la": (lambda: rise((1, creak(1.5, 300, 20, 120)[N(.2):]), (.7, tear(1.5, 1600)[N(.2):])), lambda: mix((0, 1, tear(.5, 1000)), (0, .9, many(3, .06, lambda i: hit("go", 260 + 70 * i, .3))), (0, .7, thud(60, .4)))), "da": (lambda: rise((1, creak(1.5, 170, 40, 130, "da")[N(.2):]), (.8, rumble(1.5, 60)[N(.2):])), lambda: mix((0, 1, thud(42, .9)), (0, .9, hit("da", 180, .4)), (.03, .8, debris("da", 340, 20, .9)))),
      "hon": (lambda: rise((1, wail(1.8, [220, 300, 480, 500])[:N(1.1)]), (.5, up(400, 1400, .7))), lambda: mix((0, 1, wail(1.1, [560, 420, 250], .85)), (0, .8, sweep(.7, [1600, 400], .9, env(.7, .01))))), "nuoc": (lambda: rise((1, water(1.4, 1.4)[::-1][:N(1.1)]), (.5, rumble(1.5, 60)[N(.2):])), lambda: mix((0, 1, water(1.2, 1.4)), (0, .6, thud(52, .5)))),
      "to": (lambda: rise((1, creak(1.5, 900, 40, 220)[N(.2):]), (.5, up(1500, 4000, .5))), lambda: mix((0, 1, tear(.22, 3400)), (0, .9, hit("bun", 420, .2)), (0, .4, hit("go", 600, .12)))), "bun": (lambda: rise((1, bubbles(.95, 26, 200)), (.6, rumble(1.5, 55)[N(.2):])), lambda: mix((0, 1, hit("bun", 160, .45, .5)), (.03, .7, bubbles(.7, 10, 260)))),
      "am": (lambda: rise((1, back(bell(131, 1.5, .4))[N(.4):]), (.3, up(300, 800, .5))), lambda: mix((0, 1, bell(131, 2.2)), (0, .5, thud(60, .5)))), "phep": (lambda: rise((1, back(bell(523, 1.4, .3))[N(.3):]), (.6, up(700, 3000, .5))), lambda: mix((0, 1, bell(659, .8, .3)), (0, .8, whoosh(.35, 1100)), (0, .7, thud(66, .35))))}

# the creatures of the fields. g: its voice as cry(seconds, how high), three takes of each; o: how it cries out when hurt; c: how it falls; b: a foot
def bark(p): return mix((0, 1, cry(.2, [170 * p, 260 * p, 130 * p], 1.0, .75, .5, AH, 0, .3)), (0, .3, thud(120, .1)))
B = {
 "soi": dict(b=lambda: mix((0, 1, hit("dat", 260, .12, .5)), (0, .5, hit("xuong", 1700, .05))),
             g=lambda d, p: mix((0, 1, cry(d, [118 * p, 150 * p, 142 * p, 110 * p], 1.05, .95, .45, AH, 0, .45)), (d * .72, 1, bark(p)), *(((d * .72 + .24, .8, bark(p * .95)),) if p > 1 else ())),
             o=lambda p: voice(.34, [520 * p, 880 * p, 610 * p, 400 * p], AH(.85), .15, .3) * arch(.34, .2, .6), c=lambda: mix((0, 1, voice(.8, [640, 760, 520, 360, 300], AH(.9), .1, .35, 7) * arch(.8, .15, .7)), (.62, .8, hit("thit", 110, .35, .5)))),
 "linh_khien": dict(b=lambda: mix((0, 1, hit("sat", 480, .16)), (0, .6, hit("dat", 150, .15))),
             g=lambda d, p: mix((0, 1, dark(cry(d * .6, [104 * p, 150 * p, 112 * p], 1.1, .55, .5, OH, 0, .15), 2600)), (d * .45, .9, hit("sat", 430, .3)), (d * .45 + .17, .7, hit("sat", 410, .3))),
             o=lambda p: mix((0, 1, dark(cry(.3, [170 * p, 205 * p, 120 * p], 1.05, .5, .6, EH, 0, .1), 2800)), (.02, .6, debris("sat", 900, 4, .2, 0, 1.4))), c=lambda: mix((0, .8, dark(cry(.6, [150, 120, 80], 1.1, .5, .8, OH), 2400)), (.35, 1, debris("sat", 520, 15, .75, 0, 1.6)), (.4, .7, thud(80, .4)))),
 "cung_gai": dict(b=lambda: mix((0, 1, hit("go", 420, .12)), (0, .6, tear(.12, 2200))),
             g=lambda d, p: mix((0, 1, creak(d, 520 * p, 16, 85)), (.05, .7, hiss(d * .8, 3400 * p)), (d * .3, .5, tear(d * .5, 2600))),
             o=lambda p: mix((0, 1, hit("go", 560 * p, .16)), (.02, .8, creak(.3, 640 * p, 60, 140)), (0, .4, tear(.2, 2400))), c=lambda: mix((0, 1, debris("go", 420, 16, .8)), (0, .8, creak(.7, 380, 90, 20)), (.1, .5, tear(.8, 1800)))),
 "hon_lanh": dict(b=None, g=lambda d, p: room(mix((0, 1, wail(d, [470 * p, 640 * p, 560 * p, 430 * p], .85)), (0, .6, sweep(d, [900, 2000, 1000], .6))), .8, .5),
             o=lambda p: room(mix((0, 1, voice(.35, [820 * p, 1150 * p, 760 * p], OH(.8), .15, .6) * arch(.35, .15, .6)), (0, .5, sweep(.3, [2600, 1200], .6, env(.3, .01)))), .7, .5), c=lambda: room(mix((0, 1, wail(1.2, [620, 480, 330, 210], .9)), (0, .8, sweep(1.2, [2200, 1200, 500], .7))), 1.0, .6)),
 "tu_si_suong": dict(b=lambda: mix((0, 1, hit("da", 520, .1)), (0, .7, sweep(.16, [1200, 2000, 1200], .7))),
             g=lambda d, p: room(mix(*[(i * d / 5, u(.6, 1), voice(d / 4.4, [q * p, q * 1.06 * p, q * .94 * p], V(1.05), .12, .55) * arch(d / 4.4, .3, .6)) for i, (q, V) in enumerate(zip((98, 110, 98, 87, 92), (OH, AH, EH, OH, AH)))]), .8, .35),
             o=lambda p: voice(.36, [190 * p, 240 * p, 150 * p], AH(1.0), .25, 1.4) * arch(.36, .15, .6), c=lambda: mix((0, 1, voice(.8, [150, 120, 84], OH(1.05), .2, 1.8) * arch(.8, .15, .7)), (.5, .8, tear(.5, 1300)), (.62, .6, hit("dat", 120, .3, .5)))),
 "qua_sat": dict(b=lambda: sweep(.22, [900, 420, 320], .8, env(.22, .02)), g=lambda d, p: mix(*[(i * .36, 1 - .15 * i, mix((0, 1, caw(.3, 430 * p)), (0, .35, hit("sat", 1900 * p, .25)))) for i in range(2 if d < 1 else 3)]),
             o=lambda p: mix((0, 1, caw(.22, 640 * p)), (0, .4, hit("sat", 2200, .2))), c=lambda: mix((0, 1, caw(.3, 520)), (.12, .9, flap(5, 420, .09)), (.62, .9, debris("sat", 1300, 7, .3, 0, 1.4)))),
 "linh_xuong": dict(b=lambda: mix((0, 1, hit("xuong", 760, .09)), (.02, .4, clicks(2, .06, 1200))), g=lambda d, p: mix((0, 1, clicks(int(24 * d), d, 780 * p)), (0, .8, many(4, .11, lambda i: hit("xuong", 560 * p, .08))), (0, .4, voice(d, [140 * p, 170 * p, 120 * p], AH(1.1), .5, 1.8) * arch(d, .3, .6))),
             o=lambda p: mix((0, 1, hit("xuong", 640 * p, .14)), (.03, .8, clicks(7, .2, 1000 * p))), c=lambda: mix((0, 1, clicks(34, .95, 700)), (.05, .6, hit("xuong", 380, .2)))),
 "coc_dam": dict(b=lambda: mix((0, 1, hit("bun", 240, .2, .5)), (0, .5, hit("thit", 160, .15))),
             g=lambda d, p: voice(d, [84 * p, 112 * p, 98 * p, 76 * p], OH(1.35), .8, .2, 0, .45) * arch(d, .2, .5) * (.3 + .7 * (np.sin(2 * np.pi * 17 * p * tt(d)) > -.1)),
             o=lambda p: mix((0, 1, voice(.3, [150 * p, 210 * p, 120 * p], OH(1.2), .8, .3, 0, .3) * arch(.3, .2, .5)), (0, .7, hit("bun", 420, .18))), c=lambda: mix((0, 1, voice(.5, [130, 100, 64], OH(1.4), .8, .3, 0, .4) * arch(.5, .15, .6)), (.36, 1, hit("bun", 180, .45, .6)), (.4, .5, bubbles(.5, 8, 420)))),
 "doi_do": dict(b=lambda: sweep(.18, [800, 380, 300], .8, env(.18, .02)), g=lambda d, p: mix((0, 1, screech(d * .45, 2400 * p)), (d * .5, .7, screech(d * .35, 2800 * p)), (0, .5, flap(int(6 * d) + 1, 360, .1))),
             o=lambda p: screech(.24, 3100 * p), c=lambda: mix((0, 1, screech(.5, 2700)), (.1, .8, flap(6, 340, .08)), (.65, .8, hit("thit", 170, .25, .4)))),
 "ky_si": dict(b=lambda: mix((0, 1, hit("go", 520, .12)), (.02, .4, chain(.1, 2, 2300))), g=lambda d, p: mix((0, 1, dark(cry(d, [88 * p, 122 * p, 108 * p, 82 * p], 1.25, .75, .45, OH, 0, .35), 2200)), (d * .2, .4, debris("sat", 850, 5, .4, 0, 1.4))),
             o=lambda p: mix((0, 1, dark(cry(.3, [140 * p, 170 * p, 104 * p], 1.2, .6, .5, OH, 0, .2), 2300)), (0, .7, hit("sat", 640, .3))), c=lambda: mix((0, .8, dark(cry(.6, [126, 100, 66], 1.3, .6, .7, OH, 0, .3), 2100)), (.3, 1, debris("sat", 620, 18, .85, 0, 1.6)), (.34, .8, thud(70, .5)))),
 "dom_lua": dict(b=None, g=lambda d, p: mix((0, 1, flame(d, .08)), (0, .8, crackle(d, 70)), (.05, .7, hiss(d * .8, 5200 * p)), (0, .5, sweep(d, [400 * p, 1300 * p, 600 * p], .6))),
             o=lambda p: mix((0, 1, sweep(.3, [2400 * p, 700], .8, env(.3, .01))), (0, .8, crackle(.3, 90))), c=lambda: mix((0, .7, flame(.4)), (.08, 1, hiss(1.1, 5600, .08)), (.1, .4, crackle(.9, 24)))),
 "nhen_dem": dict(b=lambda: mix(*[(i * u(.025, .04), u(.5, 1), hit("xuong", 1700 * u(.85, 1.3), .05)) for i in range(3)]), g=lambda d, p: mix((0, 1, clicks(int(34 * d), d, 2700 * p)), (0, .7, hiss(d * .8, 6200 * p))),
             o=lambda p: mix((0, 1, screech(.24, 2100 * p)), (0, .6, clicks(6, .2, 2600))), c=lambda: mix((0, 1, screech(.4, 1900)), (.15, .9, clicks(24, .95, 2300)), (.5, .5, hit("thit", 200, .2, .4)))),
}
# what is swung, by Cai, his friends and the creatures alike
SW = {"tay": lambda: mix((0, 1, whoosh(.24, 900, .8)), (.05, .4, tear(.1, 2600))), "kiem": lambda: mix((0, 1, whoosh(.28, 1200, .7)), (.04, .25, hit("thep", 2400, .4))), "thuong": lambda: mix((0, 1, whoosh(.32, 820, .8)), (.03, .35, sweep(.2, [1500, 3600, 1800], .4))), "nang": lambda: mix((0, 1, whoosh(.5, 420, 1.1)), (.05, .5, whoosh(.45, 230, .9))),
      "dao": lambda: many(2, .1, lambda i: whoosh(.17, 1700 + 200 * i, .6)), "gay": lambda: mix((0, 1, whoosh(.32, 700, .7)), (.05, .3, bell(1250 * u(.97, 1.03), .5, .3))), "cung": lambda: mix((0, 1, hit("go", 360 * u(.95, 1.05), .1)), (0, .6, hit("xuong", 240, .12)), (.01, .8, sweep(.28, [3200, 2200, 1200], .4, env(.28, .01))))}

# Cai. One step: the heel, then the toe. LAD: his throat, a young man's
def tread(heel, toe, gap=.075): return mix((0, 1, heel), (gap * u(.85, 1.2), u(.4, .6), toe))
STEP = {
 "co": lambda: mix((0, .8, tread(hit("dat", 150 * u(.9, 1.1), .14, .8), hit("dat", 210, .1, .8))), (0, .8, sweep(.17, [1700, 3400 * u(.85, 1.1), 1500], .8)), (.05, .3, tear(.11, 3000))),
 "dat": lambda: mix((0, 1, tread(hit("dat", 190 * u(.9, 1.1), .14, .4), hit("dat", 260, .1, .4))), (.01, .55, debris("da", 2300, 9, .11, 0, 1.4)), (.04, .3, sweep(.12, [2600, 1800], .7))),
 "da": lambda: mix((0, 1, tread(hit("go", 640 * u(.93, 1.07), .08), hit("go", 820, .06), .065)), (0, .6, hit("da", 950 * u(.9, 1.1), .09)), (.05, .22, sweep(.1, [3200, 2200], .6))),
 "go": lambda: mix((0, 1, tread(hit("go", 215 * u(.93, 1.07), .2, .15), hit("go", 300, .14, .15))), (0, .4, hit("go", 560, .08)), (.03, .22, creak(.16, 480 * u(.9, 1.1), 30, 70))),
 "tuyet": lambda: mix((0, 1, tear(.2, 1500 * u(.9, 1.1)) * (.4 + slow(.2, 70, 0, 1))), (.01, .5, crackle(.18, 160, 1800)), (0, .6, hit("dat", 140, .14, 1.0)), (.1, .5, tear(.12, 1900))),
 "nuoc": lambda: mix((0, 1, sweep(.3, [700, 2700 * u(.85, 1.15), 1200], 1.2, env(.3, .012))), (.03, .6, bubbles(.22, 7, 900)), (0, .5, hit("bun", 280, .15, .4)), (.1, .35, sweep(.2, [3200, 2000], .8))),
}
LAD = lambda d, pts, rough=.25, breath=.4, v=AH, k=1.02: voice(d, [p * u(.98, 1.02) for p in pts], v(k), rough, breath)
def chime(f, d=1.2): t = tt(d); return sum(a * np.sin(2 * np.pi * f * p * t) * np.exp(-t * k / d) for p, a, k in [(1, 1, 4.5), (2.0, .25, 6), (2.76, .3, 9), (5.4, .12, 18)]) * np.minimum(1, t / .003) * np.minimum(1, (t[-1] - t) / .03)
def notes(l, gap, d=1.2, less=0.0): return mix(*[(i * gap, 1 - less * i, chime(f, d)) for i, f in enumerate(l)])
def cloth(d, f=1100): return band(noise(d) * slow(d, 26, .1, 1) ** 2, f * .4, f * 3.2) * arch(d, .3, 1.0)
def sigh(d, lo=700, hi=1500): return mix((0, 1, band(noise(d), lo * .6, lo * 1.5)), (0, .7, band(noise(d), hi * .8, hi * 1.3)), (0, .3, band(noise(d), 2600, 5200)))[:N(d)] * arch(d, .22, .9)
CAI = {
 "dau": (3, lambda: mix((0, 1, LAD(.3, [[176, 226, 138], [160, 196, 124], [196, 238, 158]][R.integers(3)], .3, .45) * arch(.3, .16, .6)), (0, .35, cloth(.18)))),
 "guc": (1, lambda: mix((0, 1, LAD(1.0, [178, 188, 150, 118, 92], .35, .6, OH) * arch(1.0, .14, .8)), (.62, .6, hit("go", 390, .3)), (.78, .4, hit("go", 440, .25)), (.7, .35, hit("sat", 1250, .4)), (1.12, .9, thud(82, .5)), (1.1, .55, cloth(.4, 700)), (1.18, .35, debris("sat", 1500, 6, .35, 0, 1.4)))),
 "luot": (2, lambda: mix((0, 1, whoosh(.32, 760 * u(.93, 1.07), .9)), (.03, .5, cloth(.3, 1300)), (0, .3, hit("dat", 170, .1, .5)))),
 "uong": (1, lambda: mix((0, .8, hit("go", 780, .07)), (0, .5, sweep(.06, [500, 1500], .4)), (.05, .15, chime(2900, .25)), *[(.3 + .19 * i, .9 - .12 * i, voice(.13, [115 + 20 * i, 260 + 30 * i, 150], OH(1.1), 0, .15) * arch(.13, .5, .8)) for i in range(3)], (.32, .3, bubbles(.45, 7, 520)), (.93, .35, sigh(.35)))),
 "chuong": (2, lambda: room(mix((0, 1, bell(587.3, 3.0, .35)), (0, .35, chime(1174.7, 2.2)), (0, .12, hit("thep", 1762, .25))), 1.6, .22, 5000)),
 "het": (1, lambda: mix((0, 1, sigh(.5)), (.02, .25, LAD(.3, [150, 128, 104], .1, 1.2, OH) * arch(.3, .2, .8)))),
 "day": (1, lambda: mix((0, .7, back(sigh(.55, 800, 1700))), (.4, .8, cloth(.5, 900)), (.55, .3, debris("sat", 1700, 7, .4, 0, 1.4)), (.95, .5, STEP["dat"]()), (.8, .5, sigh(.4)))),
}
THINGS = {
 "nhat": (2, -20, lambda: mix((0, 1, cloth(.16, 1500)), (.06, .5, chime(2350 * u(.94, 1.06), .3)), (.06, .3, hit("go", 900, .06)))),
 "vang": (2, -19, lambda: mix(*[(.05 * i + u(0, .035), u(.45, 1), hit("thep", 3300 * u(.85, 1.3), .32)) for i in range(7)], (0, .4, cloth(.3, 1200)), (.3, .3, hit("dat", 260, .1, .4)))),
 "bao": (1, -18, lambda: room(mix((0, 1, notes([587.3, 740, 880, 1174.7, 1480, 1760, 2349.3], .085, 1.1, .06)), (.1, .22, sweep(1.1, [3000, 9000, 6000], .3)), (.5, .3, debris("xu", 5200, 14, .7, 0, 1.3))), 1.3, .3, 7000)),
 "mac": (2, -19, lambda: mix((0, .8, cloth(.3, 800)), (.1, .6, creak(.3, 360 * u(.9, 1.1), 40, 95)), (.42, .9, hit("sat", 1650 * u(.94, 1.06), .16)), (.47, .5, hit("sat", 2100, .1)), (.42, .4, hit("dat", 300, .1, .3)))),
 "ren": (1, -17, lambda: room(mix(*[(a, g, mix((0, 1, hit("thep", 880 * p, 1.1)), (0, .7, hit("sat", 560 * p, .4)), (0, .4, crackle(.12, 120, 3000)))) for a, g, p in ((0, 1, 1.0), (.44, .85, 1.03))]), .7, .2)),
 "ruong": (1, -18, lambda: mix((0, .8, hit("sat", 1150, .15)), (.05, .4, hit("go", 420, .12)), (.12, 1, creak(.85, 430, 14, 58)), (.12, .35, creak(.8, 900, 20, 80, "sat")), (.98, .8, hit("go", 190, .25, .2)))),
 "khoa": (1, -18, lambda: mix(*[(.095 * i + u(0, .02), u(.6, 1), mix((0, 1, hit("sat", 980 * u(.9, 1.15), .12)), (0, .6, hit("go", 330, .1)))) for i in range(5)], (.52, .9, hit("go", 210, .2, .1)))),
 "vo": (2, -16, lambda: mix((0, 1, hit("go", 165 * u(.92, 1.08), .25)), (0, .7, thud(95, .25)), (.01, 1, debris("go", 420, 20, .55, 0, 1.7)), (0, .6, tear(.25, 1700)), (.12, .35, debris("sat", 780, 4, .45, 0, 1.3)))),
 "cap": (1, -17, lambda: room(mix((0, .8, notes([293.7, 440, 587.3, 740, 880], .11, 1.5)), (.55, .9, mix(*[(0, g, chime(f, 1.7)) for f, g in ((587.3, 1), (880, .8), (1174.7, .7), (1480, .5))])), (.5, .3, bell(293.7, 2.0, .5)), (.3, .16, choir(1.6, 146.8, False))), 1.5, .28, 5000)),
 "bi-mat": (1, -19, lambda: room(mix((0, 1, chime(659.3, 1.3)), (.28, .9, chime(784, 1.3)), (.56, 1, chime(1108.7, 1.7)), (.5, .15, sweep(.9, [2500, 6000, 3500], .3))), 1.8, .45, 5000)),
 "ky-uc": (1, -18, lambda: room(mix((0, .9, back(bell(440, 1.6, .5))), (1.5, .7, chime(880, 1.5)), (1.68, .5, chime(1318.5, 1.4)), (.3, .14, choir(1.9, 220, False, False))), 1.8, .45, 4000)),
 "nut": (1, -21, lambda: mix((0, 1, hit("go", 980, .07, .1)), (.004, .3, hit("go", 1600, .04)))),
 "tui": (1, -20, lambda: mix((0, 1, cloth(.36, 750)), (.04, .55, creak(.3, 300, 35, 80)), (.02, .3, hit("sat", 1900, .1)))),
 "tui-dong": (1, -20, lambda: mix((0, 1, cloth(.24, 650)), (.2, .6, hit("dat", 230, .12, .4)), (.27, .8, hit("sat", 1750, .13)))),
 "noi": (2, -21, lambda: mix((0, 1, sweep(.26, [2200, 5200 * u(.9, 1.1), 3000], .8) * (.35 + slow(.26, 45, 0, 1))), (.2, .5, tear(.09, 3200)))),
 "than-khi": (1, -15, lambda: room(mix((0, .5, sweep(1.3, [300, 900, 3800], .5, arch(1.3, .92, 1.4))), (0, .3, choir(3.2, 146.8, False)), (1.2, 1, hit("thep", 1174.7, 1.8)), (1.2, .7, bell(293.7, 3.2, .3)), (1.25, .5, notes([587.3, 880, 1174.7, 1760], .1, 1.6)), (1.2, .5, boom(48, 1.0))), 2.0, .35, 6000)),
 "vung-lon": (1, -16, lambda: mix((0, 1, whoosh(.75, 330, 1.2)), (.08, .6, whoosh(.65, 180, 1.0)), (.2, .25, sweep(.45, [1200, 3000, 1100], .4)))),
 "dau-thep": (1, -15, lambda: room(mix((0, 1, hit("thep", 1450, .9)), (0, .7, hit("sat", 820, .4)), (.03, .5, hit("thep", 2130, .7)), (0, .3, crackle(.15, 150, 3000)), (.06, .35, sweep(.35, [5200, 3400], .3))), .8, .2)),
}

def table():      # name -> (what makes it, how loud its loudest quarter of a second is, dB)
    t = {}
    for w, q in W.items():
        ta = w.startswith("ta_")
        for i in (1, 2, 3): t[f"buoc-{w}-{i}"] = (q["b"], -17)
        for i in (1, 2): t[f"vung-{w}-{i}"] = (q["v"], -18); t[f"dong-{w}-{i}"] = (q["d"], -20)
        for i in (1, 2): t[f"keu-{w}-{i}"] = (lambda q=q, i=i, ta=ta: q["g"](u(1.0, 1.25) if ta else u(.65, .85), 1.12 if i == 1 else .96), -16); t[f"dau-{w}-{i}"] = (lambda q=q, i=i: q["g"](u(.38, .5), 1.35 if i == 1 else 1.18), -17)
        t[f"chet-{w}"] = (lambda w=w, q=q, ta=ta: mix((0, 1, q["g"](1.1 if ta else 2.0, .86)), (.7 if ta else 1.3, .9, FALL[w]()), (.7 if ta else 1.35, .8, thud(64 if ta else 40, .7))), -15)
        if not ta: t[f"gam-{w}"] = (lambda q=q: q["g"](2.4, 1.0), -14); t[f"doi-{w}"] = (lambda w=w, q=q: mix((0, 1, q["g"](3.0, 1.18)), (.9, .7, FALL[w]()), (1.25, .9, thud(34, 1.5))), -13)
    for w, q in B.items():
        for i, p in enumerate((1.0, 1.12, .9)): t[f"keu-{w}-{i + 1}"] = (lambda q=q, p=p, i=i: q["g"]((.95, .75, 1.1)[i], p), -17); t[f"dau-{w}-{i + 1}"] = (lambda q=q, p=p: q["o"](p), -18)
        for i in (1, 2): t[f"chet-{w}-{i}"] = (q["c"], -17)
        for i in (1, 2, 3):
            if q["b"]: t[f"buoc-{w}-{i}"] = (q["b"], -21)
    for w, f in SW.items():
        for i in (1, 2, 3): t[f"vung-{w}-{i}"] = (f, -18)
    for k, f in STEP.items():
        for i in (1, 2, 3, 4): t[f"chan-{k}-{i}"] = (f, -18)
    for k, (n, f) in CAI.items():
        for i in range(n): t["cai-" + k + (f"-{i + 1}" if n > 1 else "")] = (f, -15 if k == "chuong" else -17)
    for k, (n, l, f) in THINGS.items():
        for i in range(n): t[k + (f"-{i + 1}" if n > 1 else "")] = (f, l)
    for w, f in SLIDE.items(): t[f"truot-{w}"] = (f, -18)
    for k, f in HURT.items():
        for i in (1, 2, 3): t[f"trung-{k}-{i}"] = (f, -16)
    for k, f in C.items(): t["chieu-" + k] = (f, -15)
    for k, (g, s) in EL.items(): t[f"gom-{k}"] = (g, -18); t[f"no-{k}-1"] = (s, -16); t[f"no-{k}-2"] = (s, -16)
    return t
def clear(y):      # what is almost only bass would not be heard from a small loudspeaker: its overtones are brought out until a third of it lies above 250 Hz
    top = band(y, 250); share = np.sum(top ** 2) / (np.sum(y ** 2) + 1e-12)
    if share > .33: return y
    low = band(y, None, 220); e = np.sqrt(band(low ** 2, None, 12).clip(1e-12)) + 1e-9; x = band(np.tanh(3 * low / e) * e, 250, 1500); w = np.sqrt(max(0, .33 * np.sum(low ** 2) / .67 - np.sum(top ** 2)) / (np.sum(x ** 2) + 1e-12)); return y + w * x
def write(n):
    global R
    f, loud = table()[n]; R = np.random.default_rng(zlib.crc32(n.encode())); y = np.asarray(f(), float); y = band(y - y.mean(), 28); y = clear(y); y = np.trim_zeros(np.where(np.abs(y) < 1e-4 * np.max(np.abs(y)), 0, y)); on = np.argmax(np.abs(y) > .02 * np.max(np.abs(y))); y = y[max(0, on - 40):]
    e = np.convolve(y ** 2, np.ones(N(.25)) / N(.25), "same" if len(y) > N(.25) else "full"); y = y * 10 ** (loud / 20) / np.sqrt(np.max(e) + 1e-12); y = np.where(np.abs(y) > .6, np.sign(y) * (.6 + .32 * np.tanh((np.abs(y) - .6) / .32)), y)      # what would clip is pressed down softly
    q = min(N(.04), len(y) // 5); y[-q:] *= np.linspace(1, 0, q) ** 2; end = len(y) - np.argmax(np.abs(y[::-1]) > 10 ** (-62 / 20)); y = y[:end + 200]; os.makedirs(OUT, exist_ok=True); sf.write(os.path.join(OUT, n + ".ogg"), y.astype(np.float32), SR, format="OGG", subtype="VORBIS", compression_level=.72); return n, len(y) / SR
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if not a.startswith("--")]; names = [n for n in table() if not want or any(n.startswith(a) for a in want)]
    if "--ten" in sys.argv: print("\n".join(names)); sys.exit()
    with Pool() as p: l = p.map(write, names, 4)
    print(f"{len(l)} sounds, {sum(d for _, d in l):.0f} s, {sum(os.path.getsize(os.path.join(OUT, n + '.ogg')) for n, _ in l) / 1e6:.1f} MB")
