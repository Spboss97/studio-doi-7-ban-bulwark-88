"""Foley (P22's effects job): the sounds of blows, coins, doors and falls, made on the local ComfyUI server
with Stable Audio 3 Small SFX (Stability AI Community License; text encoder under the Gemma Terms).

  python foley19.py [name ...] [--redo] [--takes 4]     -> story19/sound/sfx-<name>.mp3 + sfx.json

Each sound is made several times; the take that starts at once, is loud and ends in time is kept and trimmed.
Run it with the ComfyUI portable python (it has PyAV and numpy). Tone.js stays as the page's spare for a missing sound.
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
import av
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import painter19 as P
MODEL, CLIP, RATE = "stable_audio_3_small_sfx.safetensors", "t5gemma_b_b_ul2.safetensors", 44100
# name: (what to make, longest seconds kept, volume in the page in dB)
END = ", clean close recording, no music, no voice, no background noise"
SOUNDS = {
    "swing1": ("a single fast sword whoosh through the air", 0.45, -15), "swing2": ("one quick spear swing, short airy whoosh", 0.45, -15), "swing3": ("a single light staff swish through the air", 0.45, -15),
    "hit1": ("a single sword blow landing on leather armour, short dull thud with a slice", 0.4, -11), "hit2": ("one short punchy weapon impact on a body, fantasy game hit", 0.4, -11), "hit3": ("a single blade striking a shield, short metal clang", 0.5, -14),
    "kill1": ("a monster collapses to the ground, one heavy body fall on dirt", 0.8, -9), "kill2": ("a small creature is defeated, short squelch and thud", 0.8, -9),
    "hurt1": ("one blunt punch hitting a body, short low thump", 0.4, -9), "hurt2": ("one claw slash tearing cloth, short rip and thud", 0.4, -10),
    "dash": ("a quick cloak whoosh, someone dashing past", 0.5, -13), "coin": ("a few gold coins dropping into a pouch, short bright jingle", 0.7, -14),
    "potion": ("uncorking a small glass bottle and one gulp of liquid", 1.1, -10), "level": ("a magical shimmering chime rising, short success sparkle", 1.8, -12),
    "boss": ("a huge monster roars once, deep and threatening", 2.4, -7), "dead": ("one deep funeral bell toll with a dark low rumble", 2.6, -8),
    "gate": ("a heavy wooden gate creaks open, chain rattle", 1.8, -10), "forge": ("a blacksmith hammer strikes an anvil twice, ringing metal", 1.4, -11),
    "chest": ("an old wooden treasure chest opens, hinge creak and latch click", 1.1, -11),
}


def workflow(text, seed, seconds):
    """ComfyUI's own audio_stable_audio_3 template without its prompt writer."""
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": MODEL}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "stable_audio", "device": "default"}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": text}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ""}},
        "5": {"class_type": "EmptyLatentAudio", "inputs": {"seconds": seconds, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0],
              "seed": seed, "steps": 8, "cfg": 1, "sampler_name": "lcm", "scheduler": "simple", "denoise": 1}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["7", 0], "filename_prefix": "doi7/foley", "format": "flac"}},
    }


def make(text, seed, seconds):
    pid = P.call("/prompt", {"prompt": workflow(text, seed, seconds), "client_id": "doi7-foley"})["prompt_id"]
    for _ in range(600):
        time.sleep(0.3)
        hist = P.call("/history/" + pid)
        if pid not in hist:
            continue
        st = hist[pid].get("status", {})
        if st.get("status_str") == "error":
            raise RuntimeError("ComfyUI error: " + json.dumps(st.get("messages", []))[-500:])
        for node in hist[pid].get("outputs", {}).values():
            for a in node.get("audio", []):
                data = P.call("/view?" + urllib.parse.urlencode({k: a[k] for k in ("filename", "subfolder", "type")}), timeout=60)
                with av.open(io.BytesIO(data)) as f:
                    res = av.AudioResampler(format="flt", layout="mono", rate=RATE)
                    return np.concatenate([p.to_ndarray().reshape(-1) for fr in f.decode(audio=0) for p in res.resample(fr)])
    raise RuntimeError("timed out waiting for the sound")


def cut(x, longest):
    """The first sound in x, from its start to its natural end or the longest time. Returns it with its score and facts."""
    w = RATE // 200   # 5 ms
    peak = float(np.abs(x).max()) if len(x) else 0.0
    if peak < 0.02:
        return None, -9.0, {"peak": round(peak, 3)}
    env = np.sqrt(np.convolve(x * x, np.ones(w) / w, "same"))[::w]
    top, loud = env.max(), np.nonzero(env > env.max() * 0.12)[0]
    a = max(0, int(loud[0]) - 1); n = int(longest * RATE / w); b = min(len(env), a + n)
    tail = np.nonzero(env[a:b] > top * 0.03)[0]; b = a + int(tail[-1]) + 1
    inside = float((env[a:b] ** 2).sum() / (env ** 2).sum()); rise = (int(np.argmax(env[a:b])) + 1) * 0.005
    cutoff = float(env[max(a, b - 4):b].mean() / top)          # still loud where it is cut: the sound was longer than wanted
    y = x[a * w:b * w].astype(np.float32).copy(); f = min(len(y) // 3, int(RATE * 0.06)); y[-f:] *= np.linspace(1, 0, f) ** 2; y[:w // 2] *= np.linspace(0, 1, w // 2)
    y *= 0.89 / (float(np.abs(y).max()) or 1.0)
    has_peak = float(env[a:b].max() / top)
    score = inside + has_peak - cutoff - max(0.0, rise - longest * 0.4) - (1.0 if len(y) < RATE * 0.08 else 0.0)
    return y, score, {"sec": round(len(y) / RATE, 2), "rise": round(rise, 3), "inside": round(inside, 2), "cut": round(cutoff, 2), "score": round(score, 2)}


def encode(y, path):
    with av.open(str(path), "w", format="mp3") as f:
        s = f.add_stream("libmp3lame", rate=RATE); s.layout = "mono"; s.bit_rate = 96000
        fr = av.AudioFrame.from_ndarray(y.reshape(1, -1), format="flt", layout="mono"); fr.sample_rate = RATE
        for pkt in [*s.encode(fr), *s.encode(None)]:
            f.mux(pkt)


def main(argv):
    takes = int(argv[argv.index("--takes") + 1]) if "--takes" in argv else 4
    names = [a for a in argv if a in SOUNDS] or list(SOUNDS)
    note = HERE / "sfx.json"; meta = json.loads(note.read_text(encoding="utf8")) if note.exists() else {}
    done = fail = 0
    for name in names:
        out = HERE / ("sfx-%s.mp3" % name)
        if out.exists() and "--redo" not in argv:
            continue
        text, longest, db = SOUNDS[name]; best = None
        try:
            for k in range(takes):
                y, score, facts = cut(make(text + END, 1000 * (k + 1) + sum(map(ord, name)), max(2.0, longest + 1.0)), longest)
                if y is not None and (best is None or score > best[1]):
                    best = (y, score, dict(facts, take=k + 1))
            if best is None or best[1] < 0.8:
                raise RuntimeError("no usable take: %s" % (best and best[2]))
            encode(best[0], out); meta[name] = dict(best[2], db=db, text=text); done += 1
            print("made", out.name, out.stat().st_size // 1024, "KB", json.dumps(best[2]), flush=True)
        except (RuntimeError, OSError, KeyError) as e:
            fail += 1; print("FAILED %s: %s" % (name, e), flush=True)
        note.write_text(json.dumps(meta, indent=1), encoding="utf8")
    print("FOLEY done=%d failed=%d" % (done, fail))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
