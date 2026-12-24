"""The voices of the game, in English: every line of maps/anh/*.json and maps/quai-noi.json is spoken by whoever says it, each with a voice of their own.
  python giong.py ai                 who speaks, and how the voice is described
  python giong.py doc [chi=WHO,WHO]  speaks what has not been spoken yet into am/loi/WHO/HASH.ogg; may be stopped and begun again
Runs on the Windows machine, in E:/AI/giong/kho (tuyen/giong.py and maps/ laid there): GIONG=E:/AI/giong holds may/ (audio.cpp 0.9.9) and model/ (VoxCPM2, Apache 2.0). Python with numpy, scipy and soundfile (pip install --no-deps --target E:/AI/giong/goi soundfile).
A voice is described in words once; the first thing said with it (am/mau/WHO.wav) is the pattern from which all other lines of that person are spoken, so it stays the same.
Every pattern is measured: too high or too low for that sex and age, or too near somebody else's, and another is made."""
import hashlib, io, json, os, subprocess, sys, time, urllib.error, urllib.request, wave
sys.path.insert(0, os.environ.get("GIONG", "E:/AI/giong") + "/goi")      # the Python of ComfyUI does not look at PYTHONPATH
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; MAPS = ROOT / "maps"; OUT = ROOT / "am" / "loi"
# those who are there from the beginning: sex, age
FOLK = {"cai": ("nam", 27), "bram": ("nam", 71), "odo": ("nam", 38), "maud": ("nu", 67), "gunnar": ("nam", 52), "pip": ("nam", 11), "edric": ("nam", 74), "linh_ma": ("nam", 30), "hien_gia": ("nam", 82), "elen": ("nu", 19),
        "npc_01": ("nu", 44), "npc_02": ("nam", 24), "npc_03": ("nam", 78), "npc_04": ("nu", 31), "npc_06": ("nam", 58), "npc_07": ("nam", 35), "npc_08": ("nu", 49), "npc_09": ("nam", 46), "npc_10": ("nu", 40), "lunet": ("nu", 26),
        "mari": ("nu", 20), "carys": ("nu", 30), "nesta": ("nu", 69), "lai_buon": ("nam", 55), "tho_ren": ("nam", 43), "dan_0": ("nu", 34), "dan_1": ("nam", 41), "dan_2": ("nu", 76)}
# how they sound, besides sex and age; whoever is not here gets something from GRAIN, MANNER and SPEECH by their name
SOUND = {"cai": "low quiet warm voice, tired, honest, holds back, soft British accent", "bram": "gravelly warm voice of an old ferryman, slow, dry humour", "odo": "easy-going round voice, cheerful, a little hoarse", "maud": "thin cracked voice, slow, kind, tired, country accent", "gunnar": "deep gruff loud voice, slow, northern accent",
         "pip": "high clear voice, a little breathless, curious, lively", "edric": "dry precise scholarly voice, slow, slightly nasal", "linh_ma": "hollow soldier's voice, quiet, far away, sad", "hien_gia": "low frail trembling voice, very slow, calm", "elen": "clear gentle voice, sad, soft", "lunet": "cool bright voice, clever, quick", "mari": "soft warm voice, shy but brave", "carys": "warm rich low voice, confident, playful, a smile in it, soft Welsh accent", "nesta": "smoky sharp old voice, sly, amused", "lai_buon": "smooth oily merchant's voice, quick, friendly", "tho_ren": "deep rough strong voice, short sentences"}
GRAIN = ["slightly hoarse", "clear and firm", "soft and airy", "nasal", "round and full", "dry and thin", "rough", "bright", "dark and warm", "smoky", "crisp", "muffled and gentle"]
MANNER = ["calm", "wary", "friendly", "tired", "proud", "nervous", "blunt", "dreamy", "cheerful", "bitter", "patient", "stern"]
SPEECH = ["southern English accent", "northern English accent", "Scottish accent", "Irish accent", "Welsh accent", "West Country accent", "plain British accent"]
# creatures with a mouth and a man's shape: how they are to sound, then what is done to it: lower (pitch and throat together), under (a second voice far below), cave (the room round it)
FIENDS = {"linh_khien": ("Undead soldier, deep hoarse monstrous growling voice, rasping throat, slow, menacing, horror", .60, .5, .3), "linh_xuong": ("Skeleton warrior, dry rattling hoarse voice, very low, raspy, sinister, horror", .62, .4, .5), "tu_si_suong": ("Dead monk, hollow deep hoarse voice, slow solemn whisper, dread, horror", .62, .6, .8), "cung_gai": ("Cruel woman hunter turned monster, low hoarse hissing voice, slow, sinister, horror", .70, .5, .4), "ky_si": ("Dead knight inside a closed helmet, very deep hoarse voice, slow, proud, menacing", .60, .7, .5), "hon_lanh": ("Cold ghost woman, breathy hollow hoarse voice, low, eerie, slow, haunting horror", .72, .6, 1.),
          "trum_02": ("Drowned ferryman, deep gurgling hoarse voice, slow, hungry, horror", .56, .7, .8), "trum_05": ("Mad burning priest, deep hoarse roaring voice, solemn, raging, horror", .56, .8, 1.), "trum_06": ("Ice queen turned monster, low cold hoarse woman's voice, slow, cruel, horror", .66, .8, 1.), "trum_07": ("Giant demon blacksmith king, extremely deep guttural growl, gravelly, slow, furious, horror monster", .50, .8, .6), "trum_08": ("Old warrior turned monster, deep broken hoarse voice, grief and anger, slow", .62, .5, .5), "trum_10": ("Ancient undead king, extremely deep hoarse voice, cold, slow, menacing, gravelly, horror", .52, .8, 1.),
          "phu_01": ("Scarecrow come alive, dry rustling hoarse whisper of a man, slow, sleepless, horror", .66, .4, .3), "phu_06": ("Wooden figurehead woman of a wreck, low creaking hoarse woman's voice, tender and mad, slow, horror", .68, .6, .9), "phu_07": ("Many dead soldiers speaking out of one suit of armour, deep metallic hoarse voice, slow, menacing", .56, 1., .7), "phu_10": ("Young man's dark reflection, low cold hoarse voice, mocking, slow, sinister", .78, .5, .8), "trum_gac": ("Giant gatekeeper with an iron padlock for a head, extremely deep rusty hoarse voice, slow, weary, menacing, horror", .50, .7, .8)}
PATTERN = ["The road was long, and the night was longer, but somebody had to keep the lamp burning until the morning came.", "I will tell you what I know, and after that you may do as you please. The bell has not rung here for ten years."]
MUTE = {"anselm", "npc_05"}


def name(line): return hashlib.md5(line.encode("utf8")).hexdigest()[:12]      # the Vietnamese line, as the game shows it (scripts/voice.gd reckons it the same way)


def make(who, sex, age):
    h = [int(hashlib.md5((who + k).encode()).hexdigest(), 16) for k in "abc"]; one = {"nam": ("boy", "man"), "nu": ("girl", "woman")}[sex]
    years = f"A {age} year old {one[0]}, high small child's voice" if age < 14 else f"A {age} year old {one[1]}" + (", young voice" if age < 25 else "" if age < 58 else ", ageing voice" if age < 66 else ", old wavering voice, slow")
    return {"tell": years + ", " + SOUND.get(who, f"{GRAIN[h[0] % len(GRAIN)]}, {MANNER[h[1] % len(MANNER)]}, {SPEECH[h[2] % len(SPEECH)]}"), "sex": sex, "age": age}


def bounds(v):      # how high such a voice may be, in Hz
    if v["sex"] == "quai": return 40, 900
    if v["age"] < 14: return 225, 420
    return ((150, 275) if v["age"] < 60 else (135, 285)) if v["sex"] == "nu" else ((85, 175) if v["age"] < 60 else (75, 190))


def voice_of(npc): return "nv-" + hashlib.md5(npc.encode("utf8")).hexdigest()[:8]      # one voice for one person, in however many quests he comes: Errand.voice in scripts/errand.gd is the same


def cast():      # everyone who speaks -> voice, and what each says: who -> [Vietnamese]
    who = dict(FOLK); lines = {}
    def says(w, l):
        for x in l if isinstance(l, (list, tuple)) else [l]:
            if isinstance(x, (list, tuple)): says(w, x)
            elif x: lines.setdefault("cai" if x.startswith("Cai: ") else w, []).append(x)
    J = lambda p: json.loads(p.read_text(encoding="utf8"))
    for f in sorted((MAPS / "loi").glob("*.json")):
        for w, l in J(f).items(): says("quai-" + w, list(l.values())) if isinstance(l, dict) else says(w.split("/")[0], l)      # a rival's words come in three heaps: mo, gian, nga
    for key, q in J(MAPS / "ke-an.json").items():      # whoever tells a hidden tale is one of their own
        w = "ke-" + key; who[w] = (q.get("sex", "nam" if q["who"] in ("dan_1", "linh_ma", "tho_ren", "bram", "odo", "gunnar", "edric", "hien_gia") else "nu"), q.get("age", 10 if key.startswith("c10") else 60)); says(w, [q["lines"], q["after"], q["quest"]["ask"], q["quest"]["remind"], q["quest"]["thanks"]])
    for f in sorted((MAPS / "pho").glob("*.json")) if (MAPS / "pho").exists() else []:
        for key, folk in J(f).items():
            for i, q in folk.items(): w = f"{key}-{i}"; who[w] = (q.get("sex", "nam"), q.get("age", 40)); says(w, [q.get("hello", []), [a[1:] for a in q.get("ask", [])], q.get("idle", [])])
    for f in sorted((MAPS / "nhiem-vu").glob("*.json")) if (MAPS / "nhiem-vu").exists() else []:
        for i, q in J(f).items():
            w = f"{q['map']}-{q['who']}" if q["map"].startswith(("tran-", "thanh-")) else voice_of(q["npc"])
            if w not in who: who[w] = (q.get("sex", FOLK.get(q["who"], ("nam", 40))[0]), q.get("age", FOLK.get(q["who"], ("nam", 40))[1]))
            says(w, [q["ask"], q.get("remind", ""), q["thanks"]])
            for n, s in enumerate(q["steps"]):
                if s.get("lines"): v = voice_of(s["npc"]); who.setdefault(v, (s.get("sex", FOLK.get(s.get("who"), ("nam", 40))[0]), s.get("age", FOLK.get(s.get("who"), ("nam", 40))[1]))); says(v, s["lines"])
    for w, q in J(MAPS / "quai-noi.json").items(): says("quai-" + w, [l[0] for l in sum(q.values(), [])])
    return {w: make(w, *who[w]) for w in who if w not in MUTE} | {"quai-" + w: {"tell": f[0], "lower": f[1], "under": f[2], "cave": f[3], "sex": "quai", "age": 0} for w, f in FIENDS.items()}, lines


def english():
    out = {l[0]: l[1] for q in json.loads((MAPS / "quai-noi.json").read_text(encoding="utf8")).values() for g in q.values() for l in g}
    for f in sorted(q for q in (MAPS / "anh").glob("*.json") if q.name != "giao-dien.json"): out.update(json.loads(f.read_text(encoding="utf8")))
    return out


class Speaker:
    """audio.cpp's server with the model in it, for as long as it is needed."""
    def __init__(s, part=0):      # part: several may work side by side, each with a server of its own
        s.part = part; s.PORT = 8097 + part
        home = Path(os.environ.get("GIONG", "E:/AI/giong")); c = home / f"may-chu-{part}.json"
        c.write_text(json.dumps({"host": "127.0.0.1", "port": s.PORT, "backend": "cuda", "device": 0, "threads": 4, "models": [{"id": "giong", "family": "voxcpm2", "path": (home / "model/voxcpm2-bf16.gguf").as_posix(), "task": "tts", "mode": "offline"}]}))
        s.p = subprocess.Popen([str(home / "may/audiocpp_server.exe"), "--config", str(c)], stdout=open(home / f"may-chu-{part}.txt", "w"), stderr=subprocess.STDOUT)
        for _ in range(120):
            if s.p.poll() is not None: raise SystemExit("the server fell: see may-chu-N.txt")
            try: urllib.request.urlopen(f"http://127.0.0.1:{s.PORT}/health", timeout=2).read(); return
            except OSError: time.sleep(.5)
        raise SystemExit("the server does not answer")
    def close(s): s.p.terminate(); s.p.wait(20)
    def ask(s, text, seed, pattern=None, words=""):      # a server that hangs is started anew, twice at most
        for turn in range(3):
            try: return s.ask_(text, seed, pattern)
            except OSError as e:
                if turn == 2: raise
                print("the server hangs, once more:", e, flush=True); s.p.kill(); s.p.wait(20); time.sleep(2); s.__init__(s.part)
    def ask_(s, text, seed, pattern=None):
        q = {"model": "giong", "input": text, "response_format": "wav", "options": {"seed": seed}}
        if pattern: q |= {"voice_ref": pattern.as_posix()}
        try: d = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{s.PORT}/v1/audio/speech", json.dumps(q).encode(), {"Content-Type": "application/json"}), timeout=180).read()
        except urllib.error.HTTPError as e: raise SystemExit("refused: " + e.read().decode("utf8", "replace")[:600])
        return wav(io.BytesIO(d))


def wav(f):
    import numpy as np
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768, w.getframerate()


def pitch(x, r):      # the middle of how high it is, over all pieces with a tone in them
    import numpy as np
    s = max(1, r // 12000); y = x[:len(x) // s * s].reshape(-1, s).mean(1); q = r // s; k = int(.05 * q); f = []
    for i in range(0, len(y) - k, k // 2):
        z = y[i:i + k] - y[i:i + k].mean()
        if np.sqrt((z ** 2).mean()) < .02: continue
        a = np.correlate(z, z, "full")[k - 1:]; lo, hi = q // 450, q // 60; near = a[lo:hi]; top = near.max()
        if top < .45 * a[0]: continue
        j = lo + next(n for n in range(1, len(near) - 1) if near[n] >= .88 * top and near[n] >= near[n - 1] and near[n] >= near[n + 1]) if any(near[n] >= .88 * top and near[n] >= near[n - 1] and near[n] >= near[n + 1] for n in range(1, len(near) - 1)) else lo + int(near.argmax()); f.append(q / j)
    return float(np.median(f)) if f else 0.0


def lower(x, r, k):      # pitch and throat lowered together, the pace kept: overlapping pieces laid in step with each other
    import numpy as np
    n = len(x); w = int(r * .06) // 2 * 2; hop = w // 2; win = np.hanning(w); y = np.zeros(n + 3 * w); seek = int(r * .012); X = np.concatenate([np.zeros(w), x, np.zeros(3 * w)]); T = np.arange(len(X)); prev = None; few = np.arange(0, hop, 8)
    for i in range(0, n, hop):
        best = i + w
        if prev is not None: c = np.arange(best - seek, best + seek, 24); best = int(c[int(np.argmax([np.dot(np.interp(j + few * k, T, X), prev[::8]) for j in c]))])
        p = np.interp(best + np.arange(w) * k, T, X); y[i:i + w] += p * win; prev = p[hop:]
    return y[:n]


def fiend(x, r, v):      # no throat of a living man: what the model acts, lowered, with a second voice far below, in a vault
    import numpy as np
    from scipy.signal import butter, fftconvolve, sosfilt
    x = np.concatenate([x, np.zeros(int(r * .7))]); a = lower(x, r, v["lower"]); b = lower(x, r, v["lower"] * .55); y = np.tanh(1.8 * (a / abs(a).max() + v["under"] * b / abs(b).max()))
    y = sosfilt(butter(2, 60, "high", fs=r, output="sos"), y); y = .8 * y + .5 * sosfilt(butter(2, [1200, 4200], "band", fs=r, output="sos"), y)      # words must be understood on a small loudspeaker
    m = int(r * (.25 + .6 * v["cave"])); h = np.random.default_rng(7).standard_normal(m) * np.exp(-np.linspace(0, 6.5, m)); h = sosfilt(butter(2, 2400, "low", fs=r, output="sos"), h); h /= np.sqrt((h ** 2).sum()); return y + .28 * v["cave"] * fftconvolve(y, h)[:len(y)]


def level(x, r):      # everybody equally loud, no silence before and after
    import numpy as np
    on = np.nonzero(np.abs(x) > .012 * np.abs(x).max() + .002)[0]; x = x[max(0, on[0] - r // 50):on[-1] + r // 12]; loud = np.sqrt(np.mean(x[np.abs(x) > .05 * np.abs(x).max()] ** 2)); x = x * .13 / loud; return np.where(np.abs(x) < .6, x, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)))


def ogg(f, x, r):
    import soundfile as sf
    f.parent.mkdir(parents=True, exist_ok=True); half = f.with_suffix(".tam")
    with sf.SoundFile(str(half), "w", r, 1, format="OGG", subtype="VORBIS") as o:
        for i in range(0, len(x), 4096): o.write(x[i:i + 4096])      # in pieces: libsndfile falls over a long one
    half.replace(f)      # never half a file under the right name


def book(kept, w=None):      # one book for all who work side by side: read what the others wrote, add one's own
    lock = BOOK.with_suffix(".khoa"); t = time.time()
    while True:
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
        except (FileExistsError, PermissionError):
            if time.time() - t > 20: lock.unlink(missing_ok=True)
            time.sleep(.05)
    try:
        own = kept.get(w); kept |= json.loads(BOOK.read_text(encoding="utf8")) if BOOK.exists() else {}
        if w: kept[w] = own; half = BOOK.with_suffix(".tam"); half.write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf8"); half.replace(BOOK)
    finally: lock.unlink(missing_ok=True)


def pattern(s, w, v, kept):      # the first thing somebody says: from it comes all the rest
    book(kept)
    f = OUT.parent / "mau" / (w + ".wav")
    if f.exists() and kept.get(w, {}).get("tell") == v["tell"]: return f
    lo, hi = bounds(v); seed = int(hashlib.md5(w.encode()).hexdigest()[:6], 16); best = None; mates = [q["hz"] for u, q in kept.items() if u != w and q["sex"] == v["sex"] and abs(q["age"] - v["age"]) < 12]
    for n in range(6):
        x, r = s.ask(f"({v['tell']})" + PATTERN[n % 2], seed + n); hz = pitch(x, r); bad = max(0, lo - hz, hz - hi) + (4 if v["sex"] != "quai" and any(abs(hz - m) < 3 for m in mates) else 0)      # nobody of the same sex and about the same age speaks at the same height
        if best is None or bad < best[0]: best = (bad, x, r, hz)
        if bad == 0: break
    _, x, r, hz = best; f.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(f), "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(r); o.writeframes((x * 32767).astype("<i2").tobytes())
    kept[w] = v | {"hz": round(hz), "tries": n + 1, "off": round(best[0])}; book(kept, w); return f


if __name__ == "__main__":
    voices, lines = cast(); en = english(); job = sys.argv[1] if len(sys.argv) > 1 else "ai"; only = [a[4:].split(",") for a in sys.argv if a.startswith("chi=")]; BOOK = OUT.parent / "giong.json"; arg = lambda k, d: next((a[len(k) + 1:] for a in sys.argv if a.startswith(k + "=")), d); part, parts = map(int, arg("phan", "0/1").split("/")); most = int(arg("giay", 520))      # phan=0/2 and phan=1/2 side by side: every other person each
    todo = {w: [l for l in dict.fromkeys(lines[w]) if en.get(l)] for w in lines if w in voices and (not only or w in only[0])}
    if job == "ai":
        for w, v in voices.items(): print(f"{w:26} {len(lines.get(w, [])):3} lines, {len(todo.get(w, [])):3} in English  {v['tell']}")
        print(len(voices), "voices,", sum(map(len, lines.values())), "lines,", sum(map(len, todo.values())), "in English")
    else:
        todo = {w: l for i, (w, l) in enumerate(todo.items()) if i % parts == part}; begun = time.time(); kept = json.loads(BOOK.read_text(encoding="utf8")) if BOOK.exists() else {}; made = left = 0; s = Speaker(part)
        try:
            for w, l in todo.items():
                v = voices[w]; fresh = kept.get(w, {}).get("tell") != v["tell"]; need = [x for x in l if fresh or not (OUT / w / (name(x) + ".ogg")).exists()]
                if need and time.time() - begun > most: left += len(need); continue      # ten minutes is as long as one command may last
                if not need: continue
                f = pattern(s, w, v, kept); slow = 0
                for x in need:
                    if time.time() - begun > most + 40: left += 1; continue
                    t = en[x].removeprefix("Cai: ").strip(); seed = int(name(x)[:6], 16)
                    for n in range(3):      # as long as such a line may last: a voice that runs on or breaks off is asked again
                        y, r = s.ask(t, seed + n, f); per = len(y) / r / max(6, len(t))
                        if .035 < per < .16 or len(t) < 14 and len(y) / r < 4.5: break
                    else: slow += 1
                    ogg(OUT / w / (name(x) + ".ogg"), level(fiend(y, r, v) if "lower" in v else y, r), r); made += 1
                k = kept[w]; print(f"{w:22} {k['hz']:4} Hz, off by {k['off']}, {k['tries']} tries, {len(need)} lines" + (f", {slow} of a strange length" if slow else ""), flush=True)
        finally: s.close()
        print("spoken", made, "still to do", left, "in %d s" % (time.time() - begun))
