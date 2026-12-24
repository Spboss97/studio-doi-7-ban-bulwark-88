"""Twenty quiet pieces of the Middle Ages, played by this file alone: no recording and no sample is in them.

  python tuyen/nhac-co.py            -> am/nhac-co-01.ogg ... -20.ogg, those that are not there yet
  python tuyen/nhac-co.py 3 14       -> these again

The tunes (tuyen/nhac-co.json): seventeen are Italian, of the fourteenth century, by Jacopo da Bologna, Giovanni da Cascia, Piero, Gherardello, Landini and people without a name; then Greensleeves (1580) and Scarborough Fair.
All these composers are dead for centuries and nobody has a right to ask for them. Only pitch and length of the notes were read, out of the corpus of music21. The nineteenth is an estampie made here: each part twice, with an open and a closed ending.
Instruments, all reckoned: a soft piano (three strings to a note, felt on the hammers), recorder, frame drum. Lute, harp, psaltery, vielle and organ are still here for whoever wants them back in BAND. tuyen/nhac-ai.py lets ComfyUI play them over again. Names and hours stand in scripts/songs.gd. Needs numpy, scipy, soundfile; no graphics card."""
import json, os, sys, zlib
from pathlib import Path
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
RATE = 44100; OUT = Path(__file__).resolve().parent.parent / "am"
MODES = {"dorian": [0, 2, 3, 5, 7, 9, 10], "aeolian": [0, 2, 3, 5, 7, 8, 10], "mixolydian": [0, 2, 4, 5, 7, 9, 10], "ionian": [0, 2, 4, 5, 7, 9, 11], "lydian": [0, 2, 4, 6, 7, 9, 11]}
# mode, final (midi), units in a bar, seconds of a bar, first voice, second voice, what plays the chords, drum
PIECES = {19: ("mixolydian", 55, 6, 1.75, "piano", "recorder", "piano", 0.9)}
OLD = json.loads((Path(__file__).with_suffix(".json")).read_text(encoding="utf8"))
BAND = {1: ("piano", "piano"), 2: ("recorder", "piano"), 3: ("piano", "piano"), 4: ("piano", "piano", "piano"), 5: ("piano", "piano", "piano"), 6: ("piano", "piano"), 7: ("recorder", "piano", "piano"), 8: ("piano", "piano"), 9: ("piano", "piano"), 10: ("recorder", "piano", "piano"),      # who plays which voice, the highest first
    11: ("recorder", "piano"), 12: ("piano", "piano"), 13: ("recorder", "piano"), 14: ("piano", "piano"), 15: ("piano", "piano"), 16: ("recorder", "piano"), 17: ("piano", "piano"), 18: ("piano", "piano"), 20: ("piano", "piano", "piano")}
TOWN = {11: 1.0, 12: 0.8, 13: 0.5, 19: 0.9}      # only in towns and cities there is a drum, a quick step and a strong tune; the open land is slow, low and thin
WHERE = {"piano": -0.08, "recorder": 0.22, "vielle": -0.25, "lute": -0.30, "harp": 0.32, "psaltery": 0.12, "organ": -0.05}; GAIN = {"piano": 0.42, "recorder": 0.30, "vielle": 0.34, "lute": 0.42, "harp": 0.40, "psaltery": 0.30, "organ": 0.27}
CELLS = {6: [[3, 3], [2, 1, 3], [2, 1, 2, 1], [1, 1, 1, 3], [3, 2, 1], [4, 2], [2, 2, 2]], 8: [[4, 4], [2, 2, 4], [3, 1, 4], [4, 2, 2], [3, 1, 2, 2], [2, 2, 2, 2]]}
CHORDS = [[0, 6, 0, 4], [0, 3, 6, 0], [0, 2, 6, 4], [0, 0, 6, 4], [0, 4, 3, 0], [2, 6, 0, 4]]      # one step of the mode for each bar: the bass, its third and fifth lie over it
WARMTH = {"piano": (), "lute": (1.05, 0.17, 1.9, 2.4), "harp": (1.35, 0.29, 2.6, 1.8), "psaltery": (0.95, 0.12, 2.0, 2.2)}      # how fast the partials get weaker, where it is plucked, how long it rings, how fast the high ones die
store = {}


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def band(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], "band", fs=RATE, output="sos"), x)
def low(x, f, order=2): return sosfilt(butter(order, f, "low", fs=RATE, output="sos"), x, axis=0)
def high(x, f, order=2): return sosfilt(butter(order, f, "high", fs=RATE, output="sos"), x, axis=0)


def pluck(kind, m):
    if (kind, m) in store: return store[kind, m]
    if kind == "piano": store[kind, m] = keys(m); return store[kind, m]
    slope, where, ring, damp = WARMTH[kind]; f = hz(m); long = ring * (220 / f) ** 0.35; t = np.arange(int(RATE * min(4.5, long * 2.2))) / RATE; y = np.zeros(len(t)); rng = np.random.default_rng(m * 7 + len(kind))
    for k in range(1, min(28, int(7500 / f)) + 1):
        a = abs(np.sin(np.pi * k * where)) / k ** slope; fk = f * k * np.sqrt(1 + 0.00006 * k * k)
        y += a * np.exp(-t * (1 + damp * 0.10 * (k - 1) ** 1.2) * 2.6 / long) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 0.6))
        if kind == "psaltery": y += 0.5 * a * np.exp(-t * (1 + damp * 0.10 * (k - 1) ** 1.2) * 2.9 / long) * np.sin(2 * np.pi * fk * 1.0009 * t)      # two strings for one note
    n = int(0.018 * RATE); y[:n] += 0.05 * band(rng.standard_normal(n), 500, 3500) * np.linspace(1, 0, n) ** 2; a = int(0.003 * RATE); y[:a] *= np.linspace(0, 1, a); y[-2000:] *= np.linspace(1, 0, 2000)
    store[kind, m] = y / np.abs(y).max(); return store[kind, m]


def keys(m):      # a piano played softly: felt on the hammer takes the bright partials, each note first falls quickly and then rings on, three strings not quite alike
    f = hz(m); sec = min(7.0, 5.5 * (262 / f) ** 0.4); t = np.arange(int(sec * RATE)) / RATE; y = np.zeros(len(t)); rng = np.random.default_rng(m); stiff = 0.00016 * 2 ** ((m - 57) / 9)
    for k in range(1, min(30, int(6500 / f)) + 1):
        fk = f * k * np.sqrt(1 + stiff * k * k); a = (abs(np.sin(np.pi * k / 8.3)) + 0.05) * np.exp(-((fk - f) / 1050) ** 0.85) / k ** 0.35; rate = (1.0 + 0.0011 * fk) * 1.9 / (262 / f) ** 0.45 / 1.6; e = 0.72 * np.exp(-t * rate * 1.7) + 0.28 * np.exp(-t * rate * 0.42)
        for c in ((-0.45, 0.1, 0.5) if m > 44 else (-0.25, 0.3)): y += a / 3 * e * np.sin(2 * np.pi * fk * 2 ** (c / 1200) * t + rng.uniform(0, 0.5))
    n = int(0.09 * RATE); y[:n] += 0.035 * band(rng.standard_normal(n), 90, 700) * np.exp(-np.arange(n) / RATE * 55); a = int(0.0045 * RATE); y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; y[-6000:] *= np.linspace(1, 0, 6000); return y / np.abs(y).max()


def blown(kind, m, sec, rng):      # what sounds as long as there is breath or bow
    f = hz(m); up, down = {"recorder": (0.055, 0.10), "vielle": (0.13, 0.22), "organ": (0.05, 0.12), "drone": (1.2, 1.6)}[kind]; n = int((sec + down) * RATE); t = np.arange(n) / RATE
    deep, rate = {"recorder": (0.0035, 4.7), "vielle": (0.0042, 5.1), "organ": (0.0, 1.0), "drone": (0.0012, 0.7)}[kind]; wave = deep * np.clip((t - 0.25) / 0.5, 0, 1) * np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)); drift = 0.0008 * np.sin(2 * np.pi * 0.31 * t + rng.uniform(0, 6))
    ph = 2 * np.pi * f * np.cumsum(1 + wave + drift) / RATE; y = np.zeros(n)
    if kind == "recorder": parts = {1: 1.0, 2: 0.20, 3: 0.13, 4: 0.045, 5: 0.03, 6: 0.012}
    elif kind == "organ": parts = {1: 1.0, 2: 0.22, 3: 0.16, 4: 0.06, 5: 0.04, 6: 0.015}
    else:
        body = lambda q: 0.25 + 1.0 * np.exp(-((q - 330) / 160) ** 2) + 0.75 * np.exp(-((q - 760) / 260) ** 2) + 0.35 * np.exp(-((q - 1700) / 600) ** 2); top = 3800 if kind == "vielle" else 1500
        parts = {k: body(k * f) / k ** 1.05 for k in range(1, int(top / f) + 1)}
    for k, a in parts.items(): y += a * np.sin(k * ph + (0 if kind == "recorder" else k * 1.3))
    y /= sum(parts.values()) ** 0.5 * max(1.0, sum(parts.values()) ** 0.5 * 0.9)
    air = {"recorder": 0.030, "organ": 0.010, "vielle": 0.016, "drone": 0.006}[kind]; y += air * band(rng.standard_normal(n), max(300, f * 0.9), min(7000, f * 5))
    e = np.clip(t / up, 0, 1); e = np.sin(e * np.pi / 2) ** 2; e *= np.clip((sec + down - t) / down, 0, 1) ** 1.5; swell = 1 - 0.18 * np.cos(2 * np.pi * np.clip(t / max(sec, 0.1), 0, 1)) if kind in ("vielle", "recorder") else 1.0
    return y * e * swell


def skin(rng, hard):      # a frame drum struck softly with the fingers
    t = np.arange(int(0.6 * RATE)) / RATE; f = 78 + 34 * np.exp(-t * 26); y = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 8.5) + 0.3 * np.sin(2 * np.pi * 171 * t) * np.exp(-t * 17); y += 0.12 * low(rng.standard_normal(len(t)), 1100) * np.exp(-t * 45); a = 90; y[:a] *= np.linspace(0, 1, a); return y * hard


def hall(seed, sec=2.3):      # a stone chapel, the high notes die first
    rng = np.random.default_rng(seed); n = int(sec * RATE); t = np.arange(n) / RATE; o = []
    for _ in range(2):
        w = rng.standard_normal(n); y = low(w, 900) * np.exp(-t * 6.9 / sec) * 1.6 + band(w, 900, 3200) * np.exp(-t * 6.9 / (sec * 0.72)) + high(w, 3200) * np.exp(-t * 6.9 / (sec * 0.38)) * 0.5
        y[:int(0.012 * RATE)] = 0; y *= np.clip(t / 0.03, 0, 1); o.append(y / np.sqrt((y ** 2).sum()))
    return np.stack(o, 1)


class Tune:
    """The notes: (start in units, step of the mode, length in units, strength) with step 0 the final, 7 the octave."""
    def __init__(self, mode, unit, rng): self.mode, self.unit, self.rng = MODES[mode], unit, rng; self.end = [int(q) for q in rng.choice([1, 4], 1)][0]

    def pitch(self, s): return 12 * (s // 7) + self.mode[s % 7]

    def bar(self, cell, bass, near, shape, top):      # strong notes belong to the chord, the others lead there step by step
        rng = self.rng; chord = [s for s in range(-2, top + 1) if (s - bass) % 7 in (0, 2, 4)]; a = min(chord, key=lambda s: abs(s - near) + 0.5 * rng.random()); o = [a]
        for d in shape[1:len(cell)]: o.append(int(np.clip(o[-1] + d, -2, top)))
        beat = 0; half = self.unit // 2
        for i, c in enumerate(cell):
            if beat == half: o[i] = min(chord, key=lambda s: abs(s - o[i]) + 0.3 * rng.random() + (1.6 if s == a else 0.0))      # it moves on, it does not knock twice at one door
            beat += c
        return o

    def part(self, top, start):      # eight bars; the last two are played in two ways
        rng = self.rng; cells = CELLS[self.unit]; one, two = [cells[i] for i in rng.choice(len(cells), 2, replace=False)]; shapes = [[0] + [int(q) for q in rng.choice([-1, 1, 1, -1, 2, -2], 5, p=[.3, .3, .12, .12, .08, .08])] for _ in range(2)]
        roots = CHORDS[rng.integers(len(CHORDS))] + CHORDS[rng.integers(len(CHORDS))][:2]; arch = [0.35, 0.6, 0.8, 0.55, 0.9, 0.7]; near = start; o = []; bars = []
        for i in range(6):
            cell = one if i % 2 == 0 else two; if_long = i == 3; cell = [self.unit // 2, self.unit // 2] if if_long else cell; near = 0.5 * near + 0.5 * arch[i] * top; s = self.bar(cell, roots[i], near, shapes[i % 2], top); near = s[-1]; t = i * self.unit
            for c, q in zip(cell, s): o.append((t, q, c, 1.0 if t % self.unit == 0 else 0.82)); t += c
            bars.append(roots[i])
        last = o[-1][1]; way = lambda goal: [int(round(last + (goal - last) * k)) for k in (0.35, 0.75)]; u = self.unit; t = 6 * u; ends = []
        for goal, bass in ((self.end, 4), (0, 0)):      # open: it hangs in the air; closed: it comes home, from the step below
            a, b = way(goal); b = goal - 1 if goal == 0 and rng.random() < 0.6 else goal + 1; q = u // 4 if u == 8 else 1
            ends.append(([(t, a, u // 2, 0.95), (t + u // 2, goal + 2, u // 2 - q, 0.8), (t + u - q, b, q, 0.75), (t + u, goal, u, 0.95)], [6 if goal == 0 else 6, bass]))
        return o, bars, ends


def piece(i):
    mode, final, unit, sec, first, second, under, drum = PIECES[i]; rng = np.random.default_rng(zlib.crc32(b"avalon") + 101 * (i - 1)); tune = Tune(mode, unit, rng); u = sec / unit; parts = [tune.part(9, 2), tune.part(11, 6), tune.part(9, 4)]
    fits = max(4, round(84 / (8 * sec))); order = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1), (0, 0), (0, 1)]; order = order if fits >= 7 else order[:4] + order[6:] if fits >= 5 else order[:4]
    lead = 2 * unit; total = lead + 8 * unit * len(order) + 2 * unit; n = int((total * u + 7) * RATE); dry = np.zeros((n, 2)); send = np.zeros(n)
    def put(y, at, loud, pan, wet=1.0):
        a = int(max(0.0, at) * RATE); y = y[:n - a] * loud; dry[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4); dry[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4); send[a:a + len(y)] += y * wet
    slack = lambda k=0.011: rng.normal(0, k)
    where, gain = WHERE, GAIN
    lift = {"piano": 12, "recorder": 12, "psaltery": 12, "vielle": 0, "lute": 0, "harp": 12, "organ": 12}
    def sing(kind, notes, at, loud, down=0):
        for t, s, c, v in notes:
            m = final + tune.pitch(s - down) + lift[kind]; x = at + t * u + slack(); v = v * loud * gain[kind] * rng.uniform(0.9, 1.06)
            if kind in WARMTH: put(pluck(kind, m), x, v, where[kind])
            else: put(blown(kind, m, c * u * 0.93, rng), x, v, where[kind], 1.2)
            if c * u > 0.9 and s > 0 and rng.random() < 0.16 and kind in ("recorder", "lute"): g = final + tune.pitch(s + 1 - down) + lift[kind]; put(pluck(kind, g) if kind == "lute" else blown(kind, g, 0.07, rng), x - 0.09, v * 0.5, where[kind])      # a small grace before a long note
    steps = {6: [0, 4, 7, 9, 7, 4], 8: [0, 4, 7, 9, 11, 9, 7, 4]}[unit]; thin = {6: [0, 7, 9], 8: [0, 7, 9, 7]}[unit]
    def chords(bars, at, loud, full):
        for b, r in enumerate(bars):
            r = r - 7 if r > 3 else r; run = steps if full else thin; w = unit / len(run)
            for k, s in enumerate(run):
                m = final - 12 + tune.pitch(r + s); m += 12 if m < 40 else 0; put(pluck(under, m), at + (b * unit + k * w) * u + slack(0.008), loud * (0.30 if k == 0 else 0.19) * rng.uniform(0.85, 1.05), -where[under] * 0.8)
    def beats(count, at, loud):
        for b in range(count):
            for k, v in ({6: [(0, 1.0), (3, 0.5), (5, 0.28)], 8: [(0, 1.0), (4, 0.55), (6, 0.25)]}[unit]):
                if v < 0.4 and rng.random() < 0.4: continue
                put(skin(rng, v), at + (b * unit + k) * u + slack(0.006), loud * 0.22, 0.05, 0.7)
    for m, v in ((final - 12, 0.050), (final - 5, 0.032)): put(blown("drone", m + (12 if m < 43 else 0), total * u - 1.0, rng), 0.0, v * 2.2, -0.1 if v > 0.04 else 0.15, 1.3)
    chords([0, 0], 0.0, 0.9, False); at = lead * u
    for k, (p, closed) in enumerate(order):
        body, bars, ends = parts[p]; tail, two = ends[closed]; notes = body + tail; late = k >= len(order) - 2; who = second if p == 1 else first
        sing(who, notes, at, 1.0); chords(bars + two, at, 1.0, closed or late)
        if closed and p != 1 or late: other = second if who == first else first; sing(other, [(t, s, c, v) for t, s, c, v in notes if c >= unit // 3], at, 0.42, 2 if other in ("harp", "psaltery", "piano") else 7)      # on the way back somebody goes along below, only on the longer notes
        if drum and (k > 0): beats(8, at, drum * (0.8 if k < 2 else 1.0))
        at += 8 * unit * u
    chords([0], at, 0.8, False)
    for k, s in enumerate((0, 4, 7, 11)): put(pluck("piano", final - 12 + tune.pitch(s)), at + unit * u + 0.16 * k, 0.26, 0.2)
    return finish(dry, send, 77 + i, True)


def finish(dry, send, seed, town=False):
    n = len(send); h = hall(seed); wet = np.stack([fftconvolve(send, h[:, c])[:n] for c in range(2)], 1); y = high(low(dry + wet * 0.25, 10500), 45)
    e = np.sort([float((y[a:a + 4410].mean(1) ** 2).mean()) for a in range(0, n - 4410, 4410)]); y *= min(10 ** ((-23 if town else -27) / 20) / np.sqrt(e[len(e) // 2:].mean()), 0.7 / np.abs(y).max()); f = int(4 * RATE); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; y[:2000] *= np.linspace(0, 1, 2000)[:, None]
    return y.astype(np.float32)


def old(k):      # a piece as it stands in the old books, two or three voices
    o = OLD[str(k)]; q = o["quarter"]; rng = np.random.default_rng(500 + k); end = max(a + d for v in o["voices"] for a, _, d in v); n = int((end * q + 7) * RATE); dry = np.zeros((n, 2)); send = np.zeros(n)
    def put(y, at, loud, pan, wet=1.0):
        a = int(max(0.0, at) * RATE); y = y[:n - a] * loud; dry[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4); dry[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4); send[a:a + len(y)] += y * wet
    for i, (v, kind) in enumerate(zip(o["voices"], BAND[k])):
        mean = sum(m for _, m, _ in v) / len(v); up = 12 if k in TOWN and kind in ("recorder", "psaltery") and mean < 70 or kind == "recorder" and mean < 62 or kind == "organ" and mean < 60 else 0; much = GAIN[kind] * (1.0 if i == 0 else 0.66)
        for j, (a, m, d) in enumerate(v):
            late = 1 + 0.14 * max(0.0, 1 - (end - a) / 8) ** 2; x = 0.4 + a * q * (1.0 if late == 1 else late ** 0.12) + rng.normal(0, 0.008); loud = much * rng.uniform(0.88, 1.05) * (1.0 if abs(a - round(a)) < 0.01 else 0.84)
            if kind == "piano":      # the pedal holds a note a little into the next one, then the felt falls back on the strings
                pan = 0.14 if i == 0 else -0.16 if i == len(o["voices"]) - 1 else 0.0
                def key(m_, x_, long, loud_): y = keep_(m_); r = min(len(y), int((long + 0.9) * RATE)); y = y[:r].copy(); g = min(r, int(0.7 * RATE)); y[-g:] *= np.linspace(1, 0, g) ** 1.5; put(y, x_, loud_, pan, 0.9)
                keep_ = lambda m_: pluck("piano", m_); key(m + up, x, d * q, loud * (1.0 if i == 0 else 0.92))
                if i == len(o["voices"]) - 1 and d * q > 1.0 and m > 47: key(m - 12, x + 0.012, d * q, loud * 0.55)      # the left hand takes the octave below on the long notes
                for again in np.arange(3.0, d - 0.9, 3.0): key(m + up - (0 if int(again) % 2 else 12 if m > 60 else 0), x + again * q, (d - again) * q, loud * 0.5)
            elif kind in WARMTH:
                put(pluck(kind, m + up), x, loud, WHERE[kind])
                for again in np.arange(3.0, d - 0.9, 3.0): put(pluck(kind, m + up - (0 if int(again) % 2 else 12 if m > 52 else 0)), x + again * q, loud * 0.45, WHERE[kind])      # a string dies away, a long note is touched once more
            else: put(blown(kind, m + up, max(0.09, d * q * 0.95), rng), x, loud * (0.8 if d * q < 0.2 else 1.0), WHERE[kind], 1.2)
    low_ = o["voices"][-1]
    for a, m, d in low_:
        if d * q > 1.1 and BAND[k][-1] not in ("harp", "lute", "piano"): put(pluck("harp", m), 0.4 + a * q + 0.01, 0.17, 0.3)      # a harp gives the long notes of the lowest voice their beginning
    if k in TOWN:
        for b in range(0, int(end) - 4): 
            if b >= 6 and (b % 3 == 0 or rng.random() < 0.6): put(skin(rng, TOWN[k] * (1.0 if b % 3 == 0 else 0.4)), 0.4 + b * q, 0.22, 0.05, 0.7)
    return finish(dry, send, 77 + k, k in TOWN)


def write(name, y, q=0.38):
    import soundfile as sf
    OUT.mkdir(exist_ok=True); t = OUT / (name + ".tmp")
    with sf.SoundFile(str(t), "w", RATE, 1 if y.ndim == 1 else 2, format="OGG", subtype="VORBIS", compression_level=1 - q) as f:
        for i in range(0, len(y), 8192): f.write(y[i:i + 8192])
    os.replace(t, OUT / (name + ".ogg"))


if __name__ == "__main__":
    want = [int(a) for a in sys.argv[1:]] or [i for i in range(1, 21) if not (OUT / f"nhac-co-{i:02d}.ogg").exists()]
    for i in want: y = old(i) if str(i) in OLD else piece(i); write(f"nhac-co-{i:02d}", y); print(f"nhac-co-{i:02d}  {len(y) / RATE:5.1f} s  peak {np.abs(y).max():.2f}", flush=True)
