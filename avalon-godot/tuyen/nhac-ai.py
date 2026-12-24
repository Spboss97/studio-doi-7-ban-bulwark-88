"""Lets ComfyUI (ACE-Step 1.5) play the twenty old pieces of nhac-co.py over again, with the sound of real instruments. The tune stays: the old playing is laid under it and only partly dissolved.

  <python of ComfyUI> tuyen/nhac-ai.py            -> am/nhac-ai-01.ogg ... for all that have none yet
  ... nhac-ai.py 3 14 [tan=0.7] [giong=5]          -> these again; tan: how far it is dissolved, 0 to 1; giong: another take
  ... nhac-ai.py do 3                              -> tries several, writes none, prints how near each stays to the tune

A ComfyUI that is running already is used (PORT=8190 for another door); it is only asked to queue, never stopped.
like: 1 the same notes at the same time, about 0 any other piece. What is under LEAST is not kept: the old playing stays in the game then."""
import importlib.util, json, os, sys, time, urllib.request, uuid
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; s = importlib.util.spec_from_file_location("am_thanh", HERE / "am-thanh.py"); am = importlib.util.module_from_spec(s); s.loader.exec_module(am)
OLD = json.loads((HERE / "nhac-co.json").read_text(encoding="utf8")); LEAST = 0.45; RATE = am.RATE
BASE = "medieval instrumental, early music, acoustic period instruments, high quality live recording, no vocals, no drum kit, "; TOWN = "lively medieval dance, strong rhythm, frame drum and tambourine, bright, energetic, "; LAND = "very slow, soft, sparse, low register, calm ambient background, long notes, stone chapel reverb, no percussion, "
TAGS = {1: "solo vielle fiddle with lute, plaintive, burnt fields at dawn", 2: "wooden recorder and medieval harp, green forest, warm", 3: "lute and low vielle, misty marsh, slow and thoughtful", 4: "psaltery, recorder and lute", 5: "portative organ, vielle and harp, quiet abbey, solemn",
    6: "medieval harp and vielle, flowing river at dusk, lonely", 7: "recorder, lute and vielle, old castle, noble", 8: "psaltery and harp, clear cold mountain air, delicate", 9: "vielle and lute, dark embers, low and tense but quiet", 10: "recorder, harp and vielle, shining lake, tender and hopeful",
    11: "recorder and psaltery, light frame drum, cheerful market day", 12: "lute and harp, Greensleeves, merry dance", 13: "recorder and lute, Scarborough Fair, sea breeze morning", 14: "solo lute and vielle, warm night, crickets, sleepy", 15: "medieval harp and vielle, moonlit lake, dreamy, slow",
    16: "low recorder and lute, night fog on the river, very quiet", 17: "lute and harp, night watch, lantern light, peaceful", 18: "portative organ and vielle, candle light, snow outside, still", 19: "lute, recorder and harp, tavern at night, merry", 20: "harp, recorder and vielle, lullaby, harbour at night, very soft"}


def lay(f):      # the old playing is handed to ComfyUI
    b = uuid.uuid4().hex; body = b""
    for k, v in (("subfolder", "avalon"), ("type", "input"), ("overwrite", "true")): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{f.name}"\r\nContent-Type: audio/ogg\r\n\r\n'.encode() + f.read_bytes() + f"\r\n--{b}--\r\n".encode()
    r = urllib.request.Request(f"http://127.0.0.1:{am.PORT}/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b}); o = json.loads(urllib.request.urlopen(r, timeout=60).read()); return (o["subfolder"] + "/" if o.get("subfolder") else "") + o["name"]


def play(k, name, sec, melt, seed, codes=False):
    q = OLD.get(str(k), {"quarter": 0.58})["quarter"]; bpm = 60 / q
    while bpm < 60: bpm *= 2
    return am.run({"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "ace_step_1.5_turbo_aio.safetensors"}},
        "2": {"class_type": "TextEncodeAceStepAudio1.5", "inputs": {"clip": ["1", 1], "tags": BASE + (TOWN if k in (11, 12, 13, 19) else LAND) + TAGS[k], "lyrics": "[Instrumental]", "seed": seed, "bpm": round(bpm), "duration": float(sec), "timesignature": "3", "language": "en", "keyscale": key(k), "generate_audio_codes": codes, "cfg_scale": 2.0, "temperature": 0.85, "top_p": 0.9, "top_k": 0, "min_p": 0.0}},
        "3": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["2", 0]}}, "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
        "9": {"class_type": "LoadAudio", "inputs": {"audio": name}}, "5": {"class_type": "VAEEncodeAudio", "inputs": {"audio": ["9", 0], "vae": ["1", 2]}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["5", 0], "seed": seed, "steps": 12, "cfg": 1, "sampler_name": "euler", "scheduler": "simple", "denoise": melt}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}}, **am.end_of("nhac-ai")})


def key(k):      # the last note of the lowest voice, and whether the third above it is great or small
    if str(k) not in OLD: return "G major"
    v = OLD[str(k)]["voices"]; end = v[-1][-1][1] % 12; long = np.zeros(12)
    for w in v:
        for _, m, d in w: long[(m - end) % 12] += d
    return "C C# D Eb E F F# G Ab A Bb B".split()[end] + (" major" if long[4] > long[3] else " minor")


def notes(x, hop=4410, n=16384):      # which of the twelve notes sound, ten times a second
    m = x.mean(1); w = np.hanning(n); f = np.fft.rfftfreq(n, 1 / RATE); use = (f > 120) & (f < 2200); c = np.round(12 * np.log2(f[use] / 440)).astype(int) % 12; o = []
    for i in range(0, len(m) - n, hop): a = np.abs(np.fft.rfft(m[i:i + n] * w))[use]; o.append(np.bincount(c, a, 12))
    o = np.array(o); o = np.sqrt(o / (o.sum(1, keepdims=True) + 1e-9)); return o - o.mean(1, keepdims=True)


def like(a, b):      # as near as the notes are, less what two moments of the same piece have in common anyhow
    n = min(len(a), len(b)); a, b = a[:n], b[:n]; at = lambda d: float(np.mean([(p @ q) / (np.linalg.norm(p) * np.linalg.norm(q) + 1e-9) for p, q in zip(a[max(0, d):n + min(0, d)], b[max(0, -d):n - max(0, d)])]))
    best = max(at(d) for d in range(-4, 5)); far = float(np.mean([at(d) for d in (150, 230, 310) if d < n - 50])); return (best - far) / (1 - far)


def finish(x, k):      # as quiet as the old playing, no hiss of the beginning, an end that dies away
    loud = np.sqrt((x ** 2).mean(1)); w = 2205; e = np.array([loud[i:i + w].mean() for i in range(0, len(loud) - w, w)]); on = np.nonzero(e > e.max() * 0.03)[0]; x = x[max(0, on[0] - 1) * w:(on[-1] + 2) * w].copy()
    y = am.level(x, -21.0 if k in (11, 12, 13, 19) else -25.0, 0.7); f = min(len(y) // 4, 5 * RATE); y[-f:] *= (np.linspace(1, 0, f) ** 1.3)[:, None]; g = RATE // 20; y[:g] *= np.linspace(0, 1, g)[:, None]; return y.astype(np.float32)


def main(a):
    opt = {k: float(v) for k, v in (q.split("=") for q in a if "=" in q)}; ask = "do" in a; want = [int(q) for q in a if q.isdigit()] or [k for k in range(1, 21) if not (am.OUT / f"nhac-ai-{k:02d}.ogg").exists()]
    if "PORT" in os.environ: am.PORT = int(os.environ["PORT"])
    c = am.server(); book = am.OUT / "nhac-ai.json"; keep = json.loads(book.read_text("utf8")) if book.exists() else {}
    try:
        for k in want:
            f = am.OUT / f"nhac-co-{k:02d}.ogg"; x = am.decode(f.read_bytes()); there = notes(x); name = lay(f); sec = len(x) / RATE; best = None
            for melt, codes in [(m, g) for m in (0.5, 0.65, 0.8) for g in (False, True)] if ask else [(m, bool(opt.get("ma", 0))) for m in ([opt["tan"]] if "tan" in opt else [0.8, 0.7, 0.6, 0.5])]:
                t = time.time(); seed = int(opt.get("giong", 1)) * 1000 + k; y = play(k, name, sec, melt, seed, codes); s = like(there, notes(y)); spec = np.abs(np.fft.rfft(y[:RATE * 60].mean(1))) ** 2; fr = np.fft.rfftfreq(min(len(y), RATE * 60), 1 / RATE)
                print(f"{k:02d} dissolved {melt:.2f} codes {int(codes)} like {s:.2f}  {len(y) / RATE:5.1f} s  above 4 kHz {100 * spec[fr > 4000].sum() / spec.sum():.1f} %  {time.time() - t:.0f} s", flush=True)
                if ask: am.write(f"thu-{k:02d}-{int(melt * 100)}-{int(codes)}", finish(y, k), 0.45); continue
                if s >= LEAST: best = (y, melt, s, seed); break
            if best: am.write(f"nhac-ai-{k:02d}", finish(best[0], k), 0.45); keep[f"{k:02d}"] = {"tan": best[1], "giong": round(best[2], 2), "seed": best[3]}; book.write_text(json.dumps(keep, indent=0, sort_keys=True), "utf8")
            elif not ask: print(f"{k:02d} strays from its tune, not kept", flush=True)
    finally:
        if c: c.terminate()


if __name__ == "__main__": main(sys.argv[1:])
