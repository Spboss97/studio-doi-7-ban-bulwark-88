"""The land, the thunder and the music of the fights, made by ComfyUI: Stable Audio 3 Small SFX for what is heard outside, ACE-Step 1.5 for the music.

  <python of ComfyUI> tuyen/nen-tran.py canh|sam|tran        -> everything of that kind that has no file yet
  ... nen-tran.py canh-chim nhac-trum-03 [giong=2] [luot=4]  -> these again; giong: other takes, luot: how many of each
  ... nen-tran.py chon canh-chim=2                           -> take 2 instead of the one that was chosen
Every take lies in nhac-thu/NAME-TAKE.ogg beside am/, with a picture of its notes over time (NAME.png): nothing here is chosen by ear, only by measure.
canh  30 s that go round. The tail is laid over the head.
sam   one clap each, from its first moment to its end.
tran  the music goes round too, but from one bar to another that sounds the same, so that the beat does not stumble.
A ComfyUI that is running already is used (PORT=8190); it is only asked to queue, never stopped, and never more than four at once, so that others get in between."""
import importlib.util, math, os, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; s = importlib.util.spec_from_file_location("am_thanh", HERE / "am-thanh.py"); am = importlib.util.module_from_spec(s); s.loader.exec_module(am)
RATE = am.RATE; ALL = am.OUT.parent / "nhac-thu"; NOT = ", field recording, natural, no music, no speech, no people"

AIRS = {"chim": "several small songbirds singing in a quiet green forest in the morning", "de": "crickets chirping steadily on a calm summer night", "ech": "many frogs croaking in a marsh at night", "qua": "a few crows cawing now and then over an open field, light wind", "cu": "an owl hooting now and then in a quiet forest at night, faint crickets",
    "hai-au": "seagulls calling over a harbour, soft distant waves", "soi": "wolves howling far away in the mountains at night, light wind", "lua": "a campfire burning and crackling close by, steady", "giot": "water drops falling in a large stone cave, slow, echoing", "gio-hu": "cold wind howling and whistling through ruins",
    "gio": "steady soft wind blowing over open grassland", "gio-cay": "wind rustling through the leaves of tall trees", "song": "a small river flowing over stones, steady", "thac": "a waterfall, steady rush of falling water", "bien": "calm ocean waves rolling onto a sandy beach", "rung": "deep old forest ambience, insects and distant birds, humid",
    "nha-tho": "inside a large empty stone cathedral, very quiet deep room tone, faint draught", "lang": "a quiet village at night, distant dog barking, crickets, a wooden door far away", "den": "deep low resonant drone inside an ancient stone temple, dark ambience", "duoi-nuoc": "underwater ambience, muffled deep water, slow bubbles",
    "mua-to": "heavy rain pouring down, steady downpour", "mua": "light steady rain falling on the ground", "mua-la": "rain falling on forest leaves", "soi-suc": "thick mud and water boiling and bubbling in a hot spring", "bot": "slow bubbles rising in a swamp pond", "chuong-gio": "glass wind chimes ringing softly in a light breeze",
    "bat": "a tibetan singing bowl ringing softly and long, again and again", "thuyen": "a wooden rowing boat, oars dipping in calm water, wood creaking", "ga": "chickens clucking in a farm yard", "ong": "bees buzzing around a beehive", "go-kien": "a woodpecker drumming on a tree now and then in a forest, few birds",
    "cho": "a busy medieval market square, murmuring crowd far away, no clear words", "mua-leu": "rain drumming on the canvas of a tent, heard from inside", "buom": "a wooden sailing ship, sails flapping in the wind, ropes and planks creaking"}
CLAPS = ["a loud close thunder crack followed by a long deep rolling rumble", "one distant deep thunder rolling slowly across the sky", "a sharp lightning strike and heavy thunder echoing between mountains", "low far thunder rumbling and fading away", "a violent thunderclap, deep boom, long tail"]
FIGHT = {k: v for k, v in am.M.items() if k.startswith(("danh", "trum"))}


def sfx(text, sec, seed):
    return am.send({"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "stable_audio_3_small_sfx.safetensors"}}, "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "t5gemma_b_b_ul2.safetensors", "type": "stable_audio", "device": "default"}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": text}}, "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ""}}, "5": {"class_type": "EmptyLatentAudio", "inputs": {"seconds": float(sec), "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0], "seed": seed, "steps": 8, "cfg": 1, "sampler_name": "lcm", "scheduler": "simple", "denoise": 1}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}}, **am.end_of("nen")})


def bands(x, hop=1024, n=4096, lo=60, hi=12000, many=48):      # how loud each of the bands is, over time
    m = x.mean(1); w = np.hanning(n); f = np.fft.rfftfreq(n, 1 / RATE); c = np.floor(many * np.log(np.maximum(f, 1) / lo) / np.log(hi / lo)).astype(int); use = (c >= 0) & (c < many); o = []
    for i in range(0, len(m) - n, hop): o.append(np.bincount(c[use], np.abs(np.fft.rfft(m[i:i + n] * w))[use] ** 2, many))
    return np.log10(np.array(o) + 1e-7)


def loud(x, sec): w = int(sec * RATE); return np.array([10 * math.log10(float((x[i:i + w] ** 2).mean()) + 1e-10) for i in range(0, len(x) - w + 1, w)])


def round_music(x, bpm):      # -> the part that goes round, and how good it is
    hop = 1024; F = bands(x, hop); T = len(F); up = np.maximum(np.diff(F, axis=0, prepend=F[:1]), 0).sum(1); up -= up.mean(); ac = np.fft.irfft(np.abs(np.fft.rfft(up, 2 * T)) ** 2)[:T]; at = lambda q: ac[np.round(q).astype(int)]
    best = max((float(at(p * np.arange(1, 25)).mean()), p) for p in np.arange(0.93, 1.07, 0.002) * 60 / bpm * RATE / hop); pulse, beat = best[0] / ac[0], best[1]
    e = loud(x, hop / RATE)[:T]; ok = np.nonzero(e > np.median(e) - 9)[0]; first, last_ = int(ok[0]), int(ok[-1]); G = F - F.mean(0); G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-9; W = 100; top = (-9.0, 0, 0, 0.0)
    start = [i for i in range(first + 45, first + 700) if up[i] == up[max(0, i - 8):i + 9].max()]; start = sorted(start, key=lambda i: -up[i])[:40]
    for a in start:
        for bars in range(8, 200):
            mid = a + bars * 4 * beat
            if mid + W + 5 > last_: break
            if mid - a < 0.62 * (last_ - first): continue
            for b in range(int(mid) - 3, int(mid) + 5): q = float((G[a - 40:a + W] * G[b - 40:b + W]).sum(1).mean()); top = max(top, (q + 0.3 * (b - a) / (last_ - first), a, b, q))      # rather long than quite alike
    _, a, b, q = top
    if b == 0: return None, pulse, 0.0
    a, b = a * hop, b * hop; m = np.abs(x.mean(1)); k = np.hanning(265); m = np.convolve(m, k / k.sum(), "same"); g = np.diff(m); L = RATE; A = g[a:a + L]; n = 3000; C = np.correlate(g[b - n:b + L + n], A, "valid"); b += int(np.argmax(C)) - n      # to the very moment
    f = RATE // 5; r = np.linspace(0, 1, f)[:, None]; y = x[a:b].copy(); y[:f] = y[:f] * np.sqrt(r) + x[b:b + f] * np.sqrt(1 - r); return y, pulse, q


def picture(name, takes):      # one strip for each take, low notes below
    from PIL import Image
    rows = []
    for y in takes: F = bands(y, 2048, 4096, 60, 14000, 72); F = np.clip((F - F.max() + 5.0) / 5.0, 0, 1); im = Image.fromarray((F.T[::-1] * 255).astype(np.uint8)).resize((760, 110)); rows.append(np.pad(np.array(im), ((0, 6), (0, 0)), constant_values=255))
    Image.fromarray(np.concatenate(rows)).save(ALL / (name + ".png"))


def job(name, seed):
    if name.startswith("canh-"): return sfx(AIRS[name[5:]] + NOT, 35, seed)
    if name.startswith("sam-"): return sfx(CLAPS[int(name[4:]) - 1] + NOT, 11, seed)
    old = am.run; am.run = am.send
    what, bpm, key, sec = FIGHT[name[5:]]
    try: return am.music(what, bpm, key, sec + 25, seed)
    finally: am.run = old


def take(name, x):      # -> what goes into the game, how good, what was measured
    if name.startswith("canh-"):
        e = loud(x, 0.5); on = np.nonzero(e > e.max() - 40)[0]; x = x[on[0] * RATE // 2:(on[-1] + 1) * RATE // 2]
        if len(x) < 20 * RATE: return None, -9.0, "only %.0f s" % (len(x) / RATE)
        y = am.level(am.ring(x, 30, 2.5), -24.0); e = loud(y, 1.0); jump = float(e.max() - np.median(e)); dead = float((e < np.median(e) - 18).mean()); return y, -jump / 6 - 2 * dead, "loudest second +%.1f dB, dead %.0f %%" % (jump, 100 * dead)
    if name.startswith("sam-"):
        m = np.abs(x).max(1); w = RATE // 100; e = np.array([m[i:i + w].max() for i in range(0, len(m) - w, w)]); a = max(0, int(np.nonzero(e > e.max() * 0.12)[0][0]) - 2) * w; x = x[a:a + 9 * RATE].copy(); f = int(2.5 * RATE); x[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]; x[:200] *= np.linspace(0, 1, 200)[:, None]
        sp = np.abs(np.fft.rfft(x.mean(1))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / RATE); deep = float(sp[fr < 250].sum() / sp.sum()); e = loud(x, 0.25); peak = int(np.argmax(e)) * 0.25; return am.level(x.mean(1), -16.0), deep - 0.3 * max(0.0, peak - 1.5), "%.1f s, below 250 Hz %.0f %%, loudest at %.1f s" % (len(x) / RATE, 100 * deep, peak)
    y, pulse, same = round_music(x, FIGHT[name[5:]][1])
    if y is None: return None, -9.0, "no two bars alike, pulse %.2f, %.0f s" % (pulse, len(x) / RATE)
    e = loud(y, 1.0); hole = float(np.median(e) - e.min()); y = am.level(y, -20.0 if "danh" in name else -19.0); return y, pulse + same - max(0.0, hole - 5) / 10, "pulse %.2f, the bars alike %.2f, quietest second -%.1f dB, %.0f s" % (pulse, same, hole, len(y) / RATE)


def keep(name, y): am.write(name, y.astype(np.float32), 0.35 if name.startswith("canh") else 0.45)


def main(a):
    opt = {k: v for k, v in (q.split("=") for q in a if "=" in q)}; ALL.mkdir(exist_ok=True); am.OUT.mkdir(exist_ok=True)
    if "chon" in a:
        for k, v in opt.items(): (am.OUT / (k + ".ogg")).write_bytes((ALL / f"{k}-{v}.ogg").read_bytes()); print(k, "take", v)
        return
    if "PORT" in os.environ: am.PORT = int(os.environ["PORT"])
    os.environ.setdefault("CHO", "3600"); names = ["canh-" + k for k in AIRS] + ["sam-%d" % (i + 1) for i in range(len(CLAPS))] + ["nhac-" + k for k in FIGHT]; group = {"canh": "canh-", "sam": "sam-", "tran": "nhac-"}; want = [q for q in a if "=" not in q]
    pick = [n for n in names if n in want or any(q in group and n.startswith(group[q]) and not (am.OUT / (n + ".ogg")).exists() for q in want)]; first = 10 * int(opt.get("giong", 1)); c = am.server(); t0 = time.time()
    todo = [(n, i + 1) for n in pick for i in range(int(opt.get("luot", 3)))]; sent = []; got = {}; print(len(pick), "names,", len(todo), "takes", flush=True)
    try:
        while todo or sent:
            while todo and len(sent) < 4: n, i = todo.pop(0); sent.append((n, i, job(n, sum(ord(q) * (j + 7) for j, q in enumerate(n)) + 1000 * (first + i))))
            n, i, pid = sent.pop(0)
            try: y, good, say = take(n, am.fetch(pid))
            except RuntimeError as e: y, good, say = None, -9.0, "FAIL " + str(e)[:300]
            print("%-16s %d  %5.2f  %s   (%d s)" % (n, i, good, say, time.time() - t0), flush=True)
            if y is not None: got.setdefault(n, []).append((good, i, y)); out = am.OUT; am.OUT = ALL; keep(f"{n}-{i}", y); am.OUT = out
            if not any(q[0] == n for q in todo + sent) and n in got: l = got.pop(n); best = max(l, key=lambda q: q[0]); keep(n, best[2]); picture(n, [q[2] if q[2].ndim > 1 else q[2][:, None] for q in l]); print("   ->", n, "take", best[1], flush=True)
        print("DONE", flush=True)
    finally:
        if c: c.terminate()


if __name__ == "__main__": main(sys.argv[1:])
