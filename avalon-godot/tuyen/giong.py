"""The voices of the game, in English: every line of maps/anh/*.json is spoken by whoever says it, each with a voice of their own.
  python tuyen/giong.py ai                 who speaks, with which voice
  python tuyen/giong.py doc [part=0/4]     speaks what has not been spoken yet into am/loi/WHO/HASH.ogg
  python tuyen/giong.py nghe WHO FILE.wav  one line of WHO, to listen to
Needs: pip install kokoro-onnx soundfile scipy; KOKORO=folder with kokoro-v1.0.onnx (or m.onnx) and voices-v1.0.bin (or voices.bin). Kokoro 82M: Apache 2.0.
A voice = two speakers of the model mixed, how fast, how high (it moves the throat too: a child's is small, an old one's low), how it trembles, how much breath is in it. Nobody shares one."""
import hashlib, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; MAPS = ROOT / "maps"; OUT = ROOT / "am" / "loi"
WOMEN = ["bf_emma", "bf_isabella", "bf_alice", "bf_lily", "af_heart", "af_bella", "af_kore", "af_sarah", "af_aoede", "af_nova"]
MEN = ["bm_george", "bm_fable", "bm_lewis", "bm_daniel", "am_michael", "am_fenrir", "am_onyx", "am_puck", "am_echo", "am_adam"]
# those who are there from the beginning: sex, age
FOLK = {"cai": ("nam", 27), "bram": ("nam", 71), "odo": ("nam", 38), "maud": ("nu", 67), "gunnar": ("nam", 52), "pip": ("nam", 11), "edric": ("nam", 74), "linh_ma": ("nam", 30), "hien_gia": ("nam", 82), "elen": ("nu", 19),
        "npc_01": ("nu", 44), "npc_02": ("nam", 24), "npc_03": ("nam", 78), "npc_04": ("nu", 31), "npc_06": ("nam", 58), "npc_07": ("nam", 35), "npc_08": ("nu", 49), "npc_09": ("nam", 46), "npc_10": ("nu", 40), "lunet": ("nu", 26),
        "mari": ("nu", 18), "nesta": ("nu", 69), "lai_buon": ("nam", 55), "tho_ren": ("nam", 43), "dan_0": ("nu", 34), "dan_1": ("nam", 41), "dan_2": ("nu", 76)}
# creatures with a mouth and a man's shape: deep, hoarse, a second voice an octave under it, a cellar round it. high: how low; rasp, under, cave: 0 to 1
FIENDS = {"linh_khien": ("bm_lewis", "am_onyx", .80, .7, .45, .35), "linh_xuong": ("am_adam", "bm_fable", .74, 1.0, .35, .5), "tu_si_suong": ("bm_george", "bm_lewis", .70, .55, .6, .8), "cung_gai": ("af_nicole", "bf_isabella", .74, .9, .5, .4), "ky_si": ("am_onyx", "bm_daniel", .68, .6, .7, .5), "hon_lanh": ("af_nicole", "bf_alice", .82, .5, .7, 1.0),
          "trum_02": ("bm_george", "am_echo", .66, .9, .6, .8), "trum_05": ("bm_daniel", "bm_george", .68, .7, .8, 1.0), "trum_06": ("bf_isabella", "af_nicole", .76, .45, .8, 1.0), "trum_07": ("am_fenrir", "am_onyx", .60, 1.0, .8, .5), "trum_08": ("bm_lewis", "bm_fable", .74, .6, .5, .5), "trum_10": ("am_onyx", "bm_george", .62, .7, 1.0, 1.0)}
MUTE = {"anselm", "npc_05"}


def name(line): return hashlib.md5(line.encode("utf8")).hexdigest()[:12]      # the Vietnamese line, as the game shows it (scripts/voice.gd reckons it the same way)


def make(who, sex, age, taken):
    """A voice for this one: chosen by the name, so that it stays the same; moved on until nobody else has it."""
    seed = int(hashlib.md5(who.encode()).hexdigest(), 16); pool = WOMEN if sex == "nu" or age < 14 else MEN      # a boy whose voice has not broken
    used = {p: sum(q[0] == p for q in taken) for p in pool}; first = sorted(pool, key=lambda p: (used[p], hashlib.md5((who + p).encode()).hexdigest()))      # whoever has spoken for the fewest
    for k in range(400):
        a = first[k // 40 % len(first)]; b = pool[(seed // 97 + k * 3 + 1) % len(pool)]; mix = [80, 65, 50][(seed // 13 + k // 10) % 3]
        if a != b and (a, b, mix) not in taken: break
    taken.add((a, b, mix)); r = ((seed // 1009) % 100) / 100 - .5
    if age < 14: high = (1.30 if sex == "nu" else 1.24) - .012 * (age - 8); pace, shake, breath = 1.02, 0.0, .0
    elif age < 25: high, pace, shake, breath = 1.05, 1.02, 0.0, .0
    elif age < 50: high, pace, shake, breath = 1.0, .97, 0.0, .0
    elif age < 65: high, pace, shake, breath = .96, .93, .0, .15
    else: high, pace, shake, breath = .93 - .0015 * (age - 65), .86 - .002 * (age - 65), .35 + .02 * (age - 65), .45
    return {"a": a, "b": b, "mix": mix, "high": round(high + .05 * r, 3), "pace": round(pace + .06 * r, 3), "shake": round(shake, 2), "breath": breath, "sex": sex, "age": age}


def cast():      # everyone who speaks -> voice, and what each says: who -> [Vietnamese]
    who = dict(FOLK); lines = {}
    def says(w, l):
        for x in l if isinstance(l, (list, tuple)) else [l]:
            if isinstance(x, (list, tuple)): says(w, x)
            elif x: lines.setdefault("cai" if x.startswith("Cai: ") else w, []).append(x)
    J = lambda p: json.loads(p.read_text(encoding="utf8"))
    for f in sorted((MAPS / "loi").glob("*.json")):
        for w, l in J(f).items(): says(w.split("/")[0], l)
    for key, q in J(MAPS / "ke-an.json").items():      # whoever tells a hidden tale is one of their own
        w = "ke-" + key; who[w] = (q.get("sex", "nam" if q["who"] in ("dan_1", "linh_ma", "tho_ren", "bram", "odo", "gunnar", "edric", "hien_gia") else "nu"), q.get("age", 10 if key.startswith("c10") else 60)); says(w, [q["lines"], q["after"], q["quest"]["ask"], q["quest"]["remind"], q["quest"]["thanks"]])
    for f in sorted((MAPS / "pho").glob("*.json")) if (MAPS / "pho").exists() else []:
        for key, folk in J(f).items():
            for i, q in folk.items(): w = f"{key}-{i}"; who[w] = (q.get("sex", "nam"), q.get("age", 40)); says(w, [q.get("hello", []), [a[1:] for a in q.get("ask", [])], q.get("idle", [])])
    for f in sorted((MAPS / "nhiem-vu").glob("*.json")) if (MAPS / "nhiem-vu").exists() else []:
        for i, q in J(f).items():
            w = f"{q['map']}-{q['who']}" if q["map"].startswith(("tran-", "thanh-")) else "nv-" + i
            if w not in who: who[w] = (q.get("sex", FOLK.get(q["who"], ("nam", 40))[0]), q.get("age", FOLK.get(q["who"], ("nam", 40))[1]))
            says(w, [q["ask"], q.get("remind", ""), q["thanks"]])
            for n, s in enumerate(q["steps"]):
                if s.get("lines"): v = f"nv-{i}-{n}"; who[v] = (s.get("sex", FOLK.get(s.get("who"), ("nam", 40))[0]), s.get("age", FOLK.get(s.get("who"), ("nam", 40))[1])); says(v, s["lines"])
    talk = J(MAPS / "quai-noi.json"); fiends = {w: {"a": a, "b": b, "mix": 60, "high": h, "pace": .92, "shake": .3, "breath": .5, "rasp": ra, "under": un, "cave": ca, "sex": "quai", "age": 0} for w, (a, b, h, ra, un, ca) in FIENDS.items()}
    for w, q in talk.items(): says("quai-" + w, [l[0] for l in sum(q.values(), [])])
    f = ROOT / "am" / "giong.json"; kept = J(f) if f.exists() else {}; taken = {(v["a"], v["b"], v["mix"]) for w, v in kept.items() if w in who}      # who has a voice keeps it
    return {w: kept[w] if w in kept and (kept[w]["sex"], kept[w]["age"]) == tuple(who[w]) else make(w, *who[w], taken) for w in who if w not in MUTE} | {"quai-" + w: v for w, v in fiends.items()}, lines


def english():
    out = {l[0]: l[1] for q in json.loads((MAPS / "quai-noi.json").read_text(encoding="utf8")).values() for g in q.values() for l in g}
    for f in sorted((MAPS / "anh").glob("*.json")): out.update(json.loads(f.read_text(encoding="utf8")))
    return out


class Speaker:
    def __init__(s):
        from kokoro_onnx import Kokoro
        d = Path(os.environ["KOKORO"]); p = lambda *n: str(next(d / q for q in n if (d / q).exists())); s.k = Kokoro(p("kokoro-v1.0.onnx", "m.onnx"), p("voices-v1.0.bin", "voices.bin"))
    def say(s, v, text):
        import numpy as np
        from scipy.signal import butter, resample, sosfilt
        style = s.k.get_voice_style(v["a"]) * (v["mix"] / 100) + s.k.get_voice_style(v["b"]) * (1 - v["mix"] / 100)
        x, rate = s.k.create(text, voice=style, speed=max(.5, min(2.0, v["pace"] / v["high"])), lang="en-gb" if v["a"].startswith("b") else "en-us"); x = np.asarray(x, dtype=np.float64)
        x = resample(x, int(len(x) / v["high"])); t = np.arange(len(x)) / rate; g = np.random.default_rng(len(text))      # shorter waves: higher, and a smaller throat
        if v["shake"]:      # an old voice wavers, five and a half times a second, never quite evenly
            slow = np.interp(t, np.linspace(0, t[-1], 40), g.uniform(.4, 1.0, 40)); d = .00022 * v["shake"] * slow * np.sin(2 * np.pi * 5.6 * t); x = np.interp(t - d, t, x) * (1 - .13 * v["shake"] * slow * (.5 + .5 * np.sin(2 * np.pi * 5.6 * t + .8)))
        if v["breath"]: e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); x = x + .10 * v["breath"] * e * sosfilt(butter(2, [1800, 7000], "band", fs=rate, output="sos"), g.standard_normal(len(x)))
        if v.get("rasp"): x = s.fiend(x, rate, v, g)
        loud = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) if (np.abs(x) > .01).any() else 1.0; x = np.tanh(x * .115 / loud * 1.1) / 1.1; return np.concatenate([x, np.zeros(int(rate * .08))]), rate

    def fiend(s, x, rate, v, g):      # no throat of a living man
        import numpy as np
        from scipy.signal import butter, fftconvolve, resample, sosfilt
        x = np.concatenate([x, np.zeros(int(rate * .5))]); n = len(x); t = np.arange(n) / rate; x = x / (np.abs(x).max() + 1e-9)
        # the same words an octave lower, laid under piece by piece so that they keep their pace
        w = int(rate * .06); hop = w // 2; win = np.hanning(w * 1); under = np.zeros(n + 2 * w)
        for i in range(0, n - w, hop): j = np.clip(i + w // 2 + (np.arange(w) - w // 2) * .5, 0, n - 1); under[i:i + w] += np.interp(j, np.arange(n), x) * win
        crack = np.interp(t, np.arange(0, t[-1] + .02, .013), g.uniform(0, 1, int(t[-1] / .013) + 3)[:len(np.arange(0, t[-1] + .02, .013))]); fry = .5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(34 + 22 * crack) / rate)); fry = np.convolve(fry, np.ones(60) / 60, "same")      # the voice breaks up thirty to fifty times a second
        x = x * (1 - .62 * v["rasp"] * fry * (.4 + .6 * crack)) + v["under"] * .55 * under[:n]
        air = sosfilt(butter(2, [900, 5200], "band", fs=rate, output="sos"), g.standard_normal(n)); x = np.tanh(x * (1.5 + 2.2 * v["rasp"])) + .30 * v["rasp"] * air * np.convolve(np.abs(x), np.ones(360) / 360, "same")
        x = sosfilt(butter(2, 62, "high", fs=rate, output="sos"), x); x = .75 * x + 1.1 * sosfilt(butter(2, [1100, 4200], "band", fs=rate, output="sos"), x)      # words must be understood on a small loudspeaker
        k = int(rate * (.25 + .55 * v["cave"])); room = g.standard_normal(k) * np.exp(-np.linspace(0, 6.5, k)); room = sosfilt(butter(2, 2600, "low", fs=rate, output="sos"), room); room /= np.sqrt((room ** 2).sum()); return x + .30 * v["cave"] * fftconvolve(x, room)[:n]


if __name__ == "__main__":
    voices, lines = cast(); en = english(); job = sys.argv[1] if len(sys.argv) > 1 else "ai"; import collections
    todo = [(w, l) for w in lines if w in voices for l in dict.fromkeys(lines[w]) if en.get(l)]
    if job == "ai":
        for w, v in voices.items(): print(f"{w:28} {v['sex']:4} {v['age']:3}  {v['a']}:{v['mix']} {v['b']}  high {v['high']}  pace {v['pace']}  {len(lines.get(w, []))} lines, {sum(1 for l in lines.get(w, []) if en.get(l))} in English")
        print(len(voices), "voices,", sum(map(len, lines.values())), "lines,", len(todo), "in English"); (OUT.parent / "giong.json").write_text(json.dumps(voices, ensure_ascii=False, indent=1), encoding="utf8") if OUT.parent.exists() else None
    else:
        import soundfile as sf
        s = Speaker()
        if job == "nghe": l = next(l for w, l in todo if w == sys.argv[2]); sf.write(sys.argv[3], *s.say(voices[sys.argv[2]], en[l])); print(en[l])
        else:
            i, n = map(int, ([a[5:] for a in sys.argv if a.startswith("part=")] or ["0/1"])[0].split("/")); made = 0
            for w, l in todo[i::n]:
                f = OUT / w / (name(l) + ".ogg")
                if f.exists(): continue
                f.parent.mkdir(parents=True, exist_ok=True); x, r = s.say(voices[w], en[l]); sf.write(f, x, r, format="OGG", subtype="VORBIS"); made += 1
            print("spoken", made)
