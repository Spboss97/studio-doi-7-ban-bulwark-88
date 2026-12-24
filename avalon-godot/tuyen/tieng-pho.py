"""What towns and villages sound like, all of it reckoned here: nobody's recording is in it.   python tuyen/tieng-pho.py [NAME ...]   -> am/*.ogg

canh-pho-ngay  town by day: many people talking at once a street away, feet on stone, a cart now and then, a soft even hush over all
canh-pho-dem   town by night: a few voices behind the shutters of an inn, crickets, night air
canh-xom-ngay, canh-xom-dem   the same for a village: three or four people, more air
chuong-pho  the tower bell (it told the hours: morning, noon, evening, midnight)   bua-1..3  hammer on anvil, two streets away   vo-ngua-1..2  a horse walks by   rao-1..3  somebody cries his wares, far off
What was heard: David Garrioch, Sounds of the city (Urban History, 2003); how games lay it: a bed that goes round, single sounds over it, day and night apart.
The voices are espeak-ng, many at once, each dulled by its distance: one hears that people talk, never what. Needs espeak-ng, numpy, scipy, soundfile."""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, resample_poly
import importlib.util
s = importlib.util.spec_from_file_location("nhac_co", Path(__file__).with_name("nhac-co.py")); n = importlib.util.module_from_spec(s); s.loader.exec_module(n)
RATE, band, low, high = n.RATE, n.band, n.low, n.high; SEC, OVER = 44, 4
TALK = """Good morrow, neighbour, and how goes the mill today?|They say the river rose again last night, up to the second stone.|Two loaves for a penny, and the crust is still warm.|I told him so, I told him twice, but would he listen?|Mind the cart there, mind your feet.|My sister has a boy now, a fine loud boy.|The wool came late, and half of it was wet.|Have you seen the smith? He has my good knife since Tuesday.|Ha ha ha, no, no, that was his brother!|It will rain before evening, my knee knows it.|Three, four, five, and one for the child.|Well, well, if you say so, if you say so.|He went over the bridge and never paid his toll.|Come in, sit down, there is soup in the pot.|A little to the left. No, the other left.|And then the goose ran straight into the church!|God keep you, and greet your mother from me.|That is too much, I will give you three and not a farthing more.""".split("|")
CRY = ["Fresh bread! Hot bread!", "Apples! Sweet apples!", "Fish! Fresh fish!"]
WHO = ["en-gb", "en-gb+m1", "en-gb+m2", "en-gb+m3", "en-gb+m4", "en-gb+m5", "en-gb+m6", "en-gb+m7", "en-gb+f1", "en-gb+f2", "en-gb+f3", "en-gb+f4", "en-gb-scotland", "en-gb-x-rp", "en-gb-x-gbclan"]


def speak(text, who, pitch, speed):
    with tempfile.TemporaryDirectory() as d:
        f = d + "/a.wav"; subprocess.run(["espeak-ng", "-v", who, "-p", str(pitch), "-s", str(speed), "-w", f, text], check=True, capture_output=True); x, r = sf.read(f)
    return resample_poly(x, RATE // 50, r // 50) if len(x) else np.zeros(100)


def people(rng, count, far, sec):      # count of them, each standing somewhere and talking with pauses; far: 0 near, 1 behind a wall
    o = np.zeros((sec * RATE, 2)); echo = np.zeros(sec * RATE)
    for i in range(count):
        who = WHO[int(rng.integers(len(WHO)))]; pitch = int(rng.integers(25, 75)); speed = int(rng.integers(135, 185)); off = float(rng.uniform(0.3, 1.0)); pan = float(rng.uniform(-0.85, 0.85)); t = float(rng.uniform(0, 4)); y = np.zeros(sec * RATE)
        while t < sec - 1:
            v = speak(TALK[int(rng.integers(len(TALK)))], who, pitch + int(rng.integers(-6, 7)), speed); a = int(t * RATE); v = v[:len(y) - a]; y[a:a + len(v)] += v * rng.uniform(0.6, 1.0); t += len(v) / RATE + float(rng.exponential(1.6)) + 0.4
        y = band(y, 160, max(420, 1500 - 900 * far - 500 * off)); y /= np.sqrt((y ** 2).mean()) + 1e-9; y *= 1.0 / (0.6 + 1.4 * off); o[:, 0] += y * np.cos((pan + 1) * np.pi / 4); o[:, 1] += y * np.sin((pan + 1) * np.pi / 4); echo += y
    h = n.hall(int(rng.integers(999)), 1.1); wet = np.stack([fftconvolve(echo, h[:, c])[:len(echo)] for c in range(2)], 1); o = o + 0.9 * wet; return o / np.sqrt((o ** 2).mean())


def hush(rng, lo, hi, sec):      # white noise with its edge taken off, breathing slowly
    t = np.arange(sec * RATE) / RATE; o = np.stack([band(rng.standard_normal(len(t)), lo, hi, 1) for _ in range(2)], 1); w = 1 + 0.25 * np.sin(2 * np.pi * t / 11 + rng.uniform(0, 6)) + 0.15 * np.sin(2 * np.pi * t / 4.7); o *= w[:, None]; return o / np.sqrt((o ** 2).mean())


def scatter(rng, one, every, sec):      # one(rng) laid down again and again, now here now there
    o = np.zeros((sec * RATE, 2)); t = 0.0
    while True:
        t += float(rng.exponential(every)) + 0.02; a = int(t * RATE)
        if a >= len(o): return o
        y = one(rng); y = y[:len(o) - a] * rng.uniform(0.3, 1.0); p = rng.uniform(-0.8, 0.8); o[a:a + len(y), 0] += y * np.cos((p + 1) * np.pi / 4); o[a:a + len(y), 1] += y * np.sin((p + 1) * np.pi / 4)


def foot(rng): m = int(0.09 * RATE); t = np.arange(m) / RATE; return band(rng.standard_normal(m), 250, 1700) * np.exp(-t * 60) + 0.5 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 50)
def cricket(rng):      # three or four strokes of the wing
    f = 4100 + 500 * rng.random(); o = np.zeros(int(0.35 * RATE)); m = int(0.028 * RATE); t = np.arange(m) / RATE
    for i in range(int(rng.integers(2, 5))): a = int(i * 0.052 * RATE); o[a:a + m] += np.sin(2 * np.pi * f * t) * np.sin(np.pi * np.arange(m) / m) ** 2
    return o
def cart(rng):      # wheels on stone, it comes and goes
    m = int(7 * RATE); t = np.arange(m) / RATE; k = np.repeat(rng.random(int(7 * 16) + 2), RATE // 16)[:m]; y = band(rng.standard_normal(m), 60, 420) * (0.4 + low(k, 30)) + 0.25 * band(rng.standard_normal(m), 600, 1500) * (low(k, 40) > 0.75); return y * np.sin(np.pi * t / 7) ** 2
def bell(f=196.0, sec=9.0):
    t = np.arange(int(sec * RATE)) / RATE; y = np.zeros(len(t))
    for q, a, d in ((0.5, 0.55, 0.30), (1.0, 0.8, 0.55), (1.19, 0.6, 0.75), (1.5, 0.35, 1.0), (2.0, 0.9, 1.1), (2.52, 0.3, 1.9), (3.01, 0.28, 2.4), (4.1, 0.18, 3.6), (5.4, 0.1, 5.5)): y += a * np.exp(-t * d) * (np.sin(2 * np.pi * f * q * t) + 0.5 * np.sin(2 * np.pi * f * q * 1.0015 * t))
    y[:200] *= np.linspace(0, 1, 200); return y * np.linspace(1, 0, len(t)) ** 0.5
def anvil(rng): t = np.arange(int(1.3 * RATE)) / RATE; b = 1480 * rng.uniform(0.96, 1.05); y = sum(a * np.exp(-t * d) * np.sin(2 * np.pi * b * q * t + i) for i, (q, a, d) in enumerate(((1, 1, 6), (1.62, .7, 8), (2.71, .5, 13), (3.9, .25, 20), (0.36, .5, 26)))); y += 0.5 * band(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160); return y


def away(y, cut, wet, seed): h = n.hall(seed, 1.6); y = low(np.concatenate([y, np.zeros(RATE)]), cut); w = fftconvolve(y, h.mean(1) * 1.4)[:len(y)]; y = y + wet * w; y[-RATE // 2:] *= np.linspace(1, 0, RATE // 2); return (0.7 * y / np.abs(y).max()).astype(np.float32)
def round_(x, want=-24.0):      # the tail is laid over the head, so that it goes round without a seam
    m, f = SEC * RATE, OVER * RATE; k = np.linspace(0, 1, f)[:, None]; y = np.concatenate([x[:f] * np.sqrt(k) + x[m:m + f] * np.sqrt(1 - k), x[f:m]]); y = high(y, 60); y *= 10 ** (want / 20) / np.sqrt((y ** 2).mean()); return (y * min(1.0, 0.8 / np.abs(y).max())).astype(np.float32)


def bed(kind):
    rng = np.random.default_rng({"pho-ngay": 1, "pho-dem": 2, "xom-ngay": 3, "xom-dem": 4}[kind]); L = SEC + OVER; o = lambda x: x / np.sqrt((x ** 2).mean())
    if kind == "pho-ngay": return round_(1.0 * people(rng, 16, 0.0, L) + 0.55 * hush(rng, 150, 1400, L) + low(0.35 * o(scatter(rng, foot, 0.17, L)), 2200) + 0.3 * o(scatter(rng, cart, 14, L)))
    if kind == "pho-dem": return round_(0.7 * people(rng, 6, 0.9, L) + 0.65 * hush(rng, 90, 600, L) + 0.10 * o(scatter(rng, cricket, 0.55, L)))
    if kind == "xom-ngay": return round_(0.7 * people(rng, 4, 0.25, L) + 0.6 * hush(rng, 180, 800, L) + low(0.2 * o(scatter(rng, foot, 0.6, L)), 2200))
    return round_(0.35 * people(rng, 3, 0.95, L) + 0.65 * hush(rng, 90, 420, L) + 0.15 * o(scatter(rng, cricket, 0.4, L)))


def horse(rng): 
    o = np.zeros(int(6.5 * RATE)); t = 0.2; i = 0
    while t < 5.6: a = int(t * RATE); m = int(0.11 * RATE); q = np.arange(m) / RATE; y = np.sin(2 * np.pi * (620 + 90 * (i % 2)) * q) * np.exp(-q * 75) + 0.7 * band(rng.standard_normal(m), 500, 2200) * np.exp(-q * 95); o[a:a + m] += y * np.sin(np.pi * t / 5.8) ** 1.2 * rng.uniform(0.75, 1); t += [0.30, 0.34, 0.29, 0.36][i % 4] + rng.normal(0, 0.012); i += 1
    return o


def make(k):
    if k.startswith("canh-"): return bed(k[5:])
    i = int(k[-1]) if k[-1].isdigit() else 0; rng = np.random.default_rng(40 + i)
    if k == "chuong-pho": return away(bell(), 2600, 0.8, 5)
    if k.startswith("bua"): return away(anvil(rng), 3200, 0.8, 6)
    if k.startswith("vo-ngua"): return away(horse(rng), 2200, 0.5, 7)
    return away(speak(CRY[i - 1], ["en-gb+m3", "en-gb+f2", "en-gb+m7"][i - 1], [62, 60, 50][i - 1], 105), 1300, 1.3, 8)


if __name__ == "__main__":
    for k in sys.argv[1:] or ["canh-pho-ngay", "canh-pho-dem", "canh-xom-ngay", "canh-xom-dem", "chuong-pho", "bua-1", "bua-2", "bua-3", "vo-ngua-1", "vo-ngua-2", "rao-1", "rao-2", "rao-3"]: y = make(k); n.write(k, y, 0.35); print(f"{k:14s} {len(y) / RATE:5.1f} s  peak {np.abs(y).max():.2f}", flush=True)
