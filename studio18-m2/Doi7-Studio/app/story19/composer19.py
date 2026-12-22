"""Composer (P22): the studio's music staff member. Writes each chapter's music on the local ComfyUI server
with ACE-Step 1.5 turbo (Apache-2.0): an exploring theme and a boss theme, instrumental, looping.

  python composer19.py music 1-10          story19/music/cNN-explore.mp3 and cNN-boss.mp3
  python composer19.py music 9 --redo      write again even if the file exists

The moods come from art/plan.json (the same place descriptions the painter uses). Standard library only.
"""
import json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))   # the studio's embedded python does not add the script's folder
import painter19 as P
MODEL = "ace_step_1.5_turbo_aio.safetensors"
SECONDS = 48
QUALITY = "128k"   # mp3 bitrate: the page embeds every track
STYLE = {   # chapter feature -> instruments, tempo, key
    "cracks": ("melancholic folk, solo fiddle, low drone, distant bells, soft hand drum", 76, "D minor"),
    "stream": ("pastoral fantasy, wooden flute, harp, light strings, birdsong-like woodwinds", 92, "G major"),
    "swamp": ("eerie ambient, detuned music box, low clarinet, slow heartbeat percussion, fog pads", 68, "C# minor"),
    "rails": ("industrial folk, hammered dulcimer, anvil hits, deep cello, steady march drum", 100, "E minor"),
    "graves": ("sacred dark ambient, choir pads, pipe organ, slow tolling bell", 64, "F minor"),
    "river": ("somber nautical, accordion, low strings, lapping water textures, slow waltz", 84, "A minor"),
    "ramparts": ("medieval war theme, snare drums, horns, low brass, marching strings", 110, "C minor"),
    "ice": ("cold ambient, glass harmonica, celesta, sustained strings, wind textures", 72, "B minor"),
    "lava": ("epic dark orchestral, taiko drums, low brass, distorted cello, rumbling bass", 118, "D minor"),
    "lake": ("ethereal celtic, harp arpeggios, soft female choir pads, silver bells, warm strings", 80, "E major"),
}


def workflow(tags, seed, bpm, key, seconds, fmt):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": MODEL}},
        "2": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3}},
        "3": {"class_type": "TextEncodeAceStepAudio1.5", "inputs": {"clip": ["1", 1], "tags": tags, "lyrics": "[instrumental]", "seed": seed,
              "bpm": bpm, "duration": seconds, "timesignature": "4", "language": "en", "keyscale": key, "generate_audio_codes": True,
              "cfg_scale": 2.0, "temperature": 0.85, "top_p": 0.9, "top_k": 0, "min_p": 0.0}},
        "4": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["3", 0]}},
        "5": {"class_type": "EmptyAceStep1.5LatentAudio", "inputs": {"seconds": seconds, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0],
              "seed": seed, "steps": 8, "cfg": 1, "sampler_name": "euler", "scheduler": "simple", "denoise": 1}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["7", 0], "filename_prefix": "doi7/composer", "format": fmt, "format.quality": QUALITY}},
    }


def compose(tags, seed, bpm, key, out, fmt):
    import urllib.parse
    job = P.call("/prompt", {"prompt": workflow(tags, seed, bpm, key, SECONDS, fmt), "client_id": "doi7-composer"})
    pid = job["prompt_id"]
    for _ in range(900):
        time.sleep(1)
        hist = P.call("/history/" + pid)
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError("ComfyUI error: " + json.dumps(st.get("messages", []))[-500:])
            for node in hist[pid].get("outputs", {}).values():
                for a in node.get("audio", []):
                    q = urllib.parse.urlencode({"filename": a["filename"], "subfolder": a["subfolder"], "type": a["type"]})
                    data = P.call("/view?" + q, timeout=120)
                    if len(data) < 100000:
                        raise RuntimeError("track too small (%d bytes)" % len(data))
                    out.write_bytes(data)
                    return len(data)
    raise RuntimeError("timed out waiting for the composer")


def jobs(chapters):
    plan = json.loads((HERE / "art" / "plan.json").read_text(encoding="utf8"))["chapters"]
    for ch in chapters:
        c = plan[str(ch)]
        inst, bpm, key = STYLE.get(c["feature"], STYLE["stream"])
        place = "%s, %s" % (c["name"], c["scenery"])
        yield ch, "explore", ("video game background music for exploring %s. %s. Calm, looping, no vocals, "
                              "seamless loop, retro RPG soundtrack" % (place, inst)), bpm, key
        yield ch, "boss", ("video game boss battle music in %s. %s, driving rhythm, tense and heroic, no vocals, "
                           "seamless loop, retro RPG soundtrack" % (place, inst)), bpm + 26, key


def main(argv):
    if not argv or argv[0] != "music":
        print(__doc__); return 2
    fmt = "mp3"
    global QUALITY
    if "--quality" in argv:
        QUALITY = argv[argv.index("--quality") + 1]
    outdir, redo = HERE / "music", "--redo" in argv
    outdir.mkdir(exist_ok=True)
    spec = argv[1] if len(argv) > 1 and argv[1][0].isdigit() else "1-10"
    done = fail = 0
    for ch, kind, tags, bpm, key in jobs([s for s in P.stages(spec) if s <= 10]):
        out = outdir / ("c%02d-%s.mp3" % (ch, kind))
        if out.exists() and not redo:
            continue
        t0 = time.time()
        try:
            n = compose(tags, ch * 7907 + len(kind), bpm, key, out, fmt)
            done += 1
            print("composed %s %d KB %.0fs" % (out.name, n // 1024, time.time() - t0), flush=True)
        except (RuntimeError, OSError, KeyError) as e:
            fail += 1
            print("FAILED %s: %s" % (out.name, e), flush=True)
    print("COMPOSER done=%d failed=%d" % (done, fail))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
