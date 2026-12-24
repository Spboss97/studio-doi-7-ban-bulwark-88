"""Twenty quiet pieces of the Middle Ages, played by this file alone: no recording and no sample is in them.

  python tuyen/nhac-co.py            -> am/nhac-co-01.ogg ... -20.ogg, those that are not there yet
  python tuyen/nhac-co.py 3 14       -> these again

The tunes (tuyen/nhac-co.json): old ones that people still play and love, from the thirteenth century to 1651: L'homme arme, Schiarazula Marazula, Greensleeves, Belle qui tiens ma vie, Ductia, La Mourisque, Folia, songs of Machaut, Neidhart, Encina, Henry VIII...
Their makers are dead for centuries; only pitch and length of the notes were read (from John Chambers' and Frank Nordberg's collections of ABC notation). Chords, second voices and instruments are made here: the tune comes round several times and each time somebody joins.
Instruments, all reckoned: lute, harp, psaltery, a soft piano, recorder, vielle, portative organ, frame drum. Pieces led by strings and by the piano take turns. tuyen/nhac-ai.py lets ComfyUI play them over again. Names and hours stand in scripts/songs.gd. Needs numpy, scipy, soundfile; no graphics card."""
import json, os, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
RATE = 44100; OUT = Path(__file__).resolve().parent.parent / "am"
OLD = json.loads((Path(__file__).with_suffix(".json")).read_text(encoding="utf8"))
TOWN = {11: 1.0, 12: 0.8, 13: 0.5, 19: 0.9}      # only in towns and cities there is a drum, a quick step and a strong tune; the open land is slow, low and thin
GAIN = {"piano": 0.42, "recorder": 0.30, "vielle": 0.34, "lute": 0.42, "harp": 0.40, "psaltery": 0.30, "organ": 0.27}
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


def finish(dry, send, seed, town=False):
    n = len(send); h = hall(seed); wet = np.stack([fftconvolve(send, h[:, c])[:n] for c in range(2)], 1); y = high(low(dry + wet * 0.25, 10500), 45)
    e = np.sort([float((y[a:a + 4410].mean(1) ** 2).mean()) for a in range(0, n - 4410, 4410)]); y *= min(10 ** ((-23 if town else -27) / 20) / np.sqrt(e[len(e) // 2:].mean()), 0.7 / np.abs(y).max()); f = int(4 * RATE); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; y[:2000] *= np.linspace(0, 1, 2000)[:, None]
    return y.astype(np.float32)


# who sings the tune, who joins him later, who breaks the chords under it, who holds the long notes; pieces led by strings and pieces led by the piano take turns in every place (scripts/songs.gd)
LEAD = {1: ("lute", "vielle", "harp"), 2: ("lute", "recorder", "harp"), 3: ("piano", "vielle", "piano"), 4: ("psaltery", "recorder", "lute"), 5: ("harp", "organ", "harp"), 6: ("harp", "vielle", "lute"), 7: ("piano", "recorder", "piano"), 8: ("piano", "psaltery", "piano"), 9: ("piano", "vielle", "piano"), 10: ("piano", "recorder", "harp"),
    11: ("recorder", "psaltery", "lute"), 12: ("piano", "recorder", "lute"), 13: ("lute", "recorder", "harp"), 14: ("lute", "vielle", "harp"), 15: ("piano", "vielle", "piano"), 16: ("recorder", "lute", "harp"), 17: ("piano", "harp", "piano"), 18: ("harp", "vielle", "lute"), 19: ("recorder", "psaltery", "lute"), 20: ("harp", "recorder", "lute")}
CHORD = {"dorian": {0: (0.0, 3), 3: (0.2, 4), 10: (0.15, 4), 5: (0.3, 4), 7: (0.3, 3)}, "aeolian": {0: (0.0, 3), 3: (0.2, 4), 10: (0.15, 4), 5: (0.25, 3), 7: (0.3, 3), 8: (0.45, 4)}, "ionian": {0: (0.0, 4), 5: (0.15, 4), 7: (0.12, 4), 9: (0.35, 3), 2: (0.45, 3)}, "mixolydian": {0: (0.0, 4), 10: (0.15, 4), 5: (0.15, 4), 7: (0.3, 3), 9: (0.4, 3), 2: (0.5, 3)}}      # which chords a mode has: how much each must earn its place, and its third


def harmony(notes, bar, final, minor, end):      # one chord for each bar, two where the tune asks for it; the chain that fits the tune best
    much = np.zeros(12)
    for _, m, d in notes: much[(m - final) % 12] += d
    mode = ("dorian" if much[9] >= much[8] else "aeolian") if minor else "mixolydian" if much[10] > much[11] else "ionian"; table = CHORD[mode]; cost = {r: v[0] for r, v in table.items()}; third = lambda r: table[r][1]
    half = bar / 2 if bar >= 4 else bar; count = int(np.ceil(end / half - 1e-6)); roots = list(cost); score = np.zeros((count, len(roots)))
    for i in range(count):
        for a, m, d in notes:
            o = min(a + d, (i + 1) * half) - max(a, i * half)
            if o <= 0: continue
            w = o * (1.6 if abs(a - i * half) < 0.01 else 1.0)
            for j, r in enumerate(roots): score[i, j] += w * (1.0 if (m - final - r) % 12 in (0, third(r), 7) or r == 7 and (m - final) % 12 == 11 else -0.8)
        score[i] -= [cost[r] * half * 0.5 for r in roots]
    score[0, 0] += 3; score[-1, 0] += 9; best = score[0].copy(); back = []
    for i in range(1, count):
        step = np.array([[best[a] + (-0.45 * half if a == b else -0.15 if (roots[a] - roots[b]) % 12 in (5, 7, 2, 10) else -0.4) for a in range(len(roots))] for b in range(len(roots))]); back.append(step.argmax(1)); best = step.max(1) + score[i]
    j = int(best.argmax()); way = [j]
    for b in back[::-1]: j = int(b[j]); way.append(j)
    way = way[::-1]; sharp = {i for i in range(count) for a, m, d in notes if (m - final) % 12 == 11 and i * half - 0.01 <= a < (i + 1) * half - 0.01}      # where the tune leads up to the final the fifth step becomes a great chord
    return [(roots[j], 4 if roots[j] == 7 and i in sharp else third(roots[j])) for i, j in enumerate(way)], half


def play(k):      # the tune comes round several times, each time somebody joins; one hears it and hums it
    o = OLD[str(k)]; q = o["quarter"]; bar = o["bar"]; notes = [tuple(n) for n in o["melody"]]; end = float(np.ceil(max(a + d for a, _, d in notes) / bar - 1e-6)) * bar; rng = np.random.default_rng(900 + k); town = k in TOWN; one, two, under = LEAD[k]
    final = o["final"]; minor = o["minor"]; chain, half = harmony(notes, bar, final, minor, end); mean = np.mean([m for _, m, _ in notes]); turns = int(np.clip(round((100 if town else 105) / (end * q)), 1 if end * q > 90 else 2, 6)); lead = 2 * bar; n = int(((lead + end * turns + bar) * q + 7) * RATE); dry = np.zeros((n, 2)); send = np.zeros(n)
    def put(y, at, loud, pan, wet=1.0):
        a = int(max(0.0, at) * RATE); y = y[:n - a] * loud; dry[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4); dry[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4); send[a:a + len(y)] += y * wet
    def tone(kind, m, x, sec, loud, pan):
        if kind in WARMTH: y = pluck(kind, m); r = min(len(y), int((sec + (1.0 if kind == "piano" else 1.8)) * RATE)); y = y[:r].copy(); g = min(r, int(0.6 * RATE)); y[-g:] *= np.linspace(1, 0, g) ** 1.5; put(y, x, loud, pan)
        else: put(blown(kind, m, max(0.10, sec * 0.95), rng), x, loud, pan, 1.2)
    lift = lambda kind: 12 * int(round(({"recorder": 77, "psaltery": 74, "vielle": 62, "organ": 69}.get(kind, 69 if town else 66) - mean) / 12))
    def sing(kind, at, loud, pan, plain=False, from_=-9.0):
        for a, m, d in notes:
            if a < from_: continue
            if plain and d < 0.9 and a % 1 > 0.01: continue
            beat = 1.0 if a % bar < 0.01 else 0.9 if a % 1 < 0.01 else 0.8; tone(kind, m + lift(kind), 0.3 + (at + a) * q + rng.normal(0, 0.007), d * q, GAIN[kind] * loud * beat * rng.uniform(0.92, 1.05), pan)
    base = final % 12 + 36; base += 12 if base < 41 else 0
    def broken(at, loud, busy, from_=0.0, to=None):      # the chord under the tune: bass, then its notes one after the other
        for i, (r, third) in enumerate(chain):
            t = i * half
            if t < from_ or to is not None and t >= to: continue
            root = base + r - (12 if base + r > 50 else 0); c = [root, root + 7, root + 12, root + 12 + third, root + 19, root + 24]; steps = int(round(half * (2 if busy else 1))); run = {2: [0, 3], 3: [0, 2, 3], 4: [0, 2, 3, 4], 6: [0, 1, 3, 4, 3, 2], 8: [0, 1, 2, 3, 4, 3, 2, 1]}.get(steps, [0, 2, 3, 4, 3, 2, 1, 2])[:steps]
            for j, s in enumerate(run): tone(under, c[s], 0.3 + (at + t + j * half / len(run)) * q + rng.normal(0, 0.006), half * q * (1.0 if j == 0 else 0.6), GAIN[under] * loud * (0.62 if j == 0 else 0.36) * rng.uniform(0.88, 1.06), -0.28 if s < 2 else -0.12)
    def second(at, loud):      # a second voice from the chord, long notes, never far from the tune
        last = 62.0
        for i, (r, third) in enumerate(chain):
            can = [m for m in range(52, 72) if (m - final - r) % 12 in (0, third, 7)]; m = min(can, key=lambda v: abs(v - last)); last = 0.7 * m + 0.3 * 61; tone(two if two not in ("recorder", "psaltery") else "vielle", m, 0.3 + (at + i * half) * q, half * q, GAIN["vielle"] * loud, 0.35)
    [put(blown("drone", m, (lead + end * turns) * q, rng), 0.0, v, p) for m, v, p in ((base, 0.075, -0.1), (base + 7, 0.045, 0.15))]
    for b in range(2): tone(under, base, 0.3 + b * bar * q, bar * q, GAIN[under] * 0.5, -0.2); tone(under, base + 7, 0.3 + (b * bar + bar / 2) * q, bar * q / 2, GAIN[under] * 0.3, -0.1); tone(under, base + 12, 0.3 + (b * bar + bar * 0.75) * q, bar * q / 2, GAIN[under] * 0.28, 0.0)
    at = lead
    for v in range(turns):
        late = v / max(1, turns - 1) if turns > 1 else 0.6; last = v == turns - 1 and turns > 2
        broken(at, 0.75 + 0.2 * late, town or v % 2 == 1 or v > 1); who = two if v % 3 == 1 and turns > 2 else one; sing(who, at, 1.0, 0.1)
        if v >= 1 or turns == 1: second(at, 0.34 + 0.1 * late)
        if v % 3 == 2 or turns == 2 and v == 1: sing(two if who == one else one, at, 0.45, 0.3, True)      # both together
        if turns == 1: sing(two, at, 0.5, 0.3, False, end / 2)
        if town or v >= 1:
            for b in range(int(end)):
                strong = b % bar < 0.01; hit = strong or rng.random() < (0.75 if town else 0.3)
                if hit: put(skin(rng, (TOWN.get(k, 0.32)) * (1.0 if strong else 0.42)), 0.3 + (at + b) * q, 0.24, 0.05, 0.7)
                if town and rng.random() < 0.55: put(skin(rng, TOWN[k] * 0.22), 0.3 + (at + b + 0.5) * q, 0.24, 0.1, 0.7)
        at += end
    for j, m in enumerate((base, base + 7, base + 12, base + 12 + (3 if minor else 4), base + 19)): tone(under, m, 0.3 + at * q + 0.13 * j, 3.5, GAIN[under] * (0.55 - 0.05 * j), -0.2 + 0.1 * j)
    return finish(dry, send, 77 + k, town)


def write(name, y, q=0.38):
    import soundfile as sf
    OUT.mkdir(exist_ok=True); t = OUT / (name + ".tmp")
    with sf.SoundFile(str(t), "w", RATE, 1 if y.ndim == 1 else 2, format="OGG", subtype="VORBIS", compression_level=1 - q) as f:
        for i in range(0, len(y), 8192): f.write(y[i:i + 8192])
    os.replace(t, OUT / (name + ".ogg"))


if __name__ == "__main__":
    want = [int(a) for a in sys.argv[1:]] or [i for i in range(1, 21) if not (OUT / f"nhac-co-{i:02d}.ogg").exists()]
    for i in want: y = play(i); write(f"nhac-co-{i:02d}", y); print(f"nhac-co-{i:02d}  {len(y) / RATE:5.1f} s  peak {np.abs(y).max():.2f}", flush=True)
