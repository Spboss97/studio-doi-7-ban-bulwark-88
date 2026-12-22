"""Painter (P20): the studio's image staff member. Sends paint jobs to a local ComfyUI server
(Z-Image-Turbo, Apache-2.0) and saves the results for the story maps.

  python painter19.py bg 1-10            map backgrounds m001.png ... (story19/bg)
  python painter19.py bg 11,12 --redo    paint again even if the file exists
  python painter19.py art 1-10           each chapter's objects (art/raw/cNN-kind.png), then cut and packed
                                         into art/atlas.png by art/art_pack19.py
  python painter19.py --check            is the painter's server up

Prompts come from chatgpt/PROMPTS-100-MAP.md (one fenced block per stage, written from the chapter script).
The server must listen on 127.0.0.1 (ComfyUI portable: python_embeded\\python.exe -s ComfyUI\\main.py --listen 127.0.0.1).
Only the standard library is used, so the studio's own python runs it.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = "http://127.0.0.1:8188"
MODEL = {"unet": "z_image_turbo_int8_convrot.safetensors", "clip": "qwen_3_4b_fp8_mixed.safetensors", "vae": "ae.safetensors"}
NEGATIVE_HINT = " Clean edges, crisp pixels, an empty and quiet place. The scenery runs off all four edges of the picture."   # it cannot follow a "no": what is named gets painted, a watermark too


def call(path, data=None, timeout=60):
    req = urllib.request.Request(SERVER + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"} if data is not None else {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %d: %s" % (e.code, e.read().decode("utf8", "replace")[:600]))
    return json.loads(body) if body[:1] in (b"{", b"[") else body


def workflow(prompt, seed, w, h, steps=8):
    """Z-Image-Turbo as in ComfyUI's own image_z_image_turbo_int8 template."""
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": MODEL["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODEL["clip"], "type": "lumina2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": MODEL["vae"]}},
        "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
        "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0],
                                                   "seed": seed, "steps": steps, "cfg": 1, "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "doi7/painter"}},
    }


def paint(prompt, seed, w, h, out):
    job = call("/prompt", {"prompt": workflow(prompt, seed, w, h), "client_id": "doi7-painter"})
    pid = job["prompt_id"]
    for _ in range(600):
        time.sleep(1)
        hist = call("/history/" + pid)
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError("ComfyUI error: " + json.dumps(st.get("messages", []))[:400])
            for node in hist[pid].get("outputs", {}).values():
                for im in node.get("images", []):
                    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
                    data = call("/view?" + q, timeout=120)
                    if len(data) < 20000:
                        raise RuntimeError("image too small (%d bytes): blank?" % len(data))
                    out.write_bytes(data)
                    return len(data)
    raise RuntimeError("timed out waiting for the painter")


LANDMARK = {
    "tree": "a single tree", "rock": "a single big stone boulder", "wall": "a short broken wall built of stone blocks, crumbling at one end",
    "ghost_lantern": "an old iron hand lantern glowing with pale green light", "mushroom": "a wild forest mushroom with a wide brown cap and a plain pale stem",
    "mushroom_ring": "a cluster of five wild brown mushrooms", "castle_rubble": "a heap of broken grey stone blocks", "fallen_masonry": "two broken fallen stone columns",
    "sunken_boat": "a broken old wooden rowing boat", "thorn_bush": "a dry thorny bramble bush", "silver_hedge": "a trimmed rectangular garden hedge, a low green wall of dense leaves with silver frost on top", "war_banner_pole": "a tattered red war flag on a wooden pole",
    "mossy_rock": "a big grey stone boulder with moss on top", "river_stones": "three smooth grey river stones", "birch_tree": "a birch tree with a white trunk",
    # one bare word is a riddle for the painter ("a yew" came back as a cactus): say what the thing looks like
    "yew": "an old yew tree with a thick gnarled trunk and a dense dark green crown", "silver_apple": "a small apple tree with silver leaves and many round silver apples",
    "mud_pool": "a wide flat swamp pond, a low oval of murky brown water with lily pads and bubbles, edged with a thin rim of mud", "reed": "a clump of tall marsh cattails with brown tops",
    "dragon_bone": "a huge dragon skull with horns and sharp teeth, old ivory bone", "vent": "a small cone of black volcanic rock with glowing orange lava in its open top",
    "campfire_logs": "a small campfire of burning logs",
    "ruined_house": "a burnt ruined village house with a collapsed roof", "bonfire": "a large crackling bonfire on a ring of stones",
    "war_banner": "two tall tattered war banners on poles", "house": "a small medieval village house with a thatched roof",
    "dead_tree": "a twisted dead leafless tree", "city_gate": "a fortified stone city gate with two towers",
    "great_tree": "an enormous ancient tree with a huge trunk and roots", "standing_stones": "three tall grey stone monoliths carved with runes, side by side",
    "pine": "a tall pine tree", "bone_pile": "a pile of old bones and skulls", "hut": "a small wooden hut on stilts",
    "reeds": "a clump of tall reeds and cattails", "crystal_spire": "a tall glowing crystal spire", "broken_tower": "a crumbling broken stone watchtower",
    "mine_mouth": "a timber-framed mine entrance in a rock face", "grave_cross": "a group of old graves with stone crosses",
    "shipwreck": "a wrecked wooden ship lying on its side", "lighthouse": "an old stone lighthouse with a glowing lantern",
    "wall_seg": "a long section of castle rampart wall with battlements",
    "deer_antler_totem": "a carved wooden totem pole crowned with a pair of deer antlers (no animal)",
    "frozen_horse_statue": "an ice statue of a horse, clearly a frozen sculpture", "stone_angel_statue": "a weathered stone statue of an angel", "lava_vent": "a volcanic vent with glowing lava bubbling out",
}


def art_jobs(chapters):
    plan = json.loads((HERE / "art" / "plan.json").read_text(encoding="utf8"))["chapters"]
    jobs = []
    for ch in chapters:
        c = plan.get(str(ch))
        if not c:
            continue
        kinds = list(c["kinds"])
        pack = HERE / "packs" / ("map%02d.json" % ch)
        if pack.is_file():
            p = json.loads(pack.read_text(encoding="utf8"))
            kinds += [k for k in (p.get("props") or []) + (p.get("obstacles") or []) if isinstance(k, str) and re.fullmatch(r"[a-z_]{2,30}", k)]
        for k in dict.fromkeys(kinds):
            what = LANDMARK.get(k, "a " + k.replace("_", " "))
            # the model runs at cfg 1 and cannot follow a "no": every thing named here gets painted, so name only the object
            jobs.append((ch, k, "Pixel art game icon of %s. %s. One isolated object, front view at eye level, clean dark outline, "
                         "16-bit style, crisp pixels, rich shading, centered with a wide empty margin. "
                         "The background is one flat solid magenta colour #FF00FF from edge to edge, also directly below the object."
                         % (what, c["mood"][0].upper() + c["mood"][1:])))
    return jobs


# the people of the camps: one leader a chapter, and the traders and villagers every camp shares (kept under chapter 1)
PEOPLE = {
    (1, "npc_lead"): "an old village chief with a grey beard, a wounded arm in a bandage, brown wool coat and a walking stick",
    (2, "npc_lead"): "a middle-aged hunter in a green hood with a longbow on the back and fur boots",
    (3, "npc_lead"): "an old widow in a black shawl and long dark dress holding a small lantern",
    (4, "npc_lead"): "a sturdy miner with a red beard, a candle helmet and a pickaxe on the shoulder",
    (5, "npc_lead"): "a silent monk with a kind round face, brown eyes and a short beard, a plain brown robe with the hood down, holding a small writing slate",
    (6, "npc_lead"): "a young ferry boy in a flat cap, rolled up trousers and a striped shirt holding a wooden oar",
    (7, "npc_lead"): "an old retired soldier with a white moustache, a dented breastplate and a worn red cloak",
    (8, "npc_lead"): "the pale blue ghost of a fallen soldier in torn armour, softly glowing",
    (9, "npc_lead"): "a blind old sage with a white cloth over the eyes, a long white beard, an ochre robe and a staff",
    (10, "npc_lead"): "a teenage village girl with long brown hair, a simple white and green dress and a flower crown",
    (1, "npc_market"): "a cheerful travelling merchant with a big backpack full of bottles and a yellow scarf",
    (1, "npc_smith"): "a strong blacksmith in a leather apron holding a hammer",
    (1, "npc_folk0"): "a village woman with brown braids, a white headscarf and a long blue apron dress, carrying a bread basket",
    (1, "npc_folk1"): "a farmer in a straw hat and a brown vest holding a hoe",
    (1, "npc_folk2"): "an old village grandmother in a red shawl leaning on a cane",
}


def people_jobs():
    return [(ch, k, "Pixel art game character of %s. One full body person standing, seen from the front at eye level, head to feet, clean dark outline, "
             "16-bit style, crisp pixels, rich shading, centered with a wide empty margin. "
             "The background is one flat solid magenta colour #FF00FF from edge to edge, also directly below the feet." % what) for (ch, k), what in PEOPLE.items()]


def pack_python():
    import os
    for p in (os.environ.get("DOI7_ART_PYTHON"), r"E:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe", sys.executable):
        if p and Path(p).is_file():
            return p
    return sys.executable


def stage_prompts():
    text = (HERE / "chatgpt" / "PROMPTS-100-MAP.md").read_text(encoding="utf8")
    out = {}
    for m in re.finditer(r"^## m(\d{3})\.png.*?```\n(.*?)\n```", text, re.S | re.M):
        p = " ".join(m.group(2).split())
        # the painter writes down any figure it reads ("15%" ended up on the walls), so the sizes are said in words
        for a, b in ((r"Create a \d+x\d+ landscape image\.", "A wide landscape picture."), (r"LAYOUT \(important\): ", ""), (r"TOP \d+%", "narrow top strip"), (r"BOTTOM \d+%", "narrow bottom strip"),
                     (r" \(about \d+%[^)]*\)", ""), (r"broken walls, a training yard, an armory", "broken walls and torn banners"), (r"\bCENTER\b", "whole centre"), (r"hunting ground \d+ of \d+, ", "a hunting ground "), (r" No characters, [^.]*\.", ""), (r" Unique composition, [^.]*\.", ""), (r": NO large objects, [^.]*\.", "."), (r"\d+(?:\.\d+)?\s?%", "a small part")):
            p = re.sub(a, b, p)
        out[int(m.group(1))] = p
    return out


def stages(spec):
    got = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        got += range(int(a), int(b or a) + 1)
    return [s for s in got if 1 <= s <= 100]


def main(argv):
    global SERVER
    if "--server" in argv:
        SERVER = argv[argv.index("--server") + 1].rstrip("/")
    if argv and argv[0] == "free":   # give the graphics card back: an idle painter holding 6 GB once made a language model 16 times slower
        try:
            q = call("/queue")
            if q.get("queue_running") or q.get("queue_pending"):
                print("PAINTER busy, keeps the card"); return 0
            req = urllib.request.Request(SERVER + "/free", data=b'{"unload_models":true,"free_memory":true}', headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=60).read()
            print("PAINTER card freed"); return 0
        except (OSError, ValueError) as e:
            print("PAINTER not reachable: %s" % e); return 1
    if "--check" in argv or not argv:
        try:
            dev = call("/system_stats")["devices"][0]
            print("PAINTER OK", dev["name"], int(dev["vram_total"] / 2**20), "MB")
            return 0
        except OSError as e:
            print("PAINTER DOWN", e)
            return 1
    if argv[0] == "bg":
        prompts, outdir, redo = stage_prompts(), HERE / "bg", "--redo" in argv
        other = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else 0   # another picture for the same words
        outdir.mkdir(exist_ok=True)
        done = fail = 0
        for s in stages(argv[1] if len(argv) > 1 else "1-100"):
            out = outdir / ("m%03d.png" % s)
            if out.exists() and not redo:
                continue
            t0 = time.time()
            try:
                n = paint(prompts[s] + NEGATIVE_HINT, s * 7919 + 17 + 1000003 * other, 1344, 896, out)
                done += 1
                print("painted m%03d.png %d KB %.0fs" % (s, n // 1024, time.time() - t0), flush=True)
            except (RuntimeError, OSError, KeyError) as e:
                fail += 1
                print("FAILED m%03d: %s" % (s, e), flush=True)
        print("PAINTER BG done=%d failed=%d" % (done, fail))
        return 1 if fail else 0
    if argv[0] == "art":
        import subprocess
        raw, redo = HERE / "art" / "raw", "--redo" in argv
        raw.mkdir(parents=True, exist_ok=True)
        done = fail = 0
        painted = set()
        only = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
        for ch, kind, prompt in (people_jobs() if "people" in argv else art_jobs([s for s in stages(argv[1] if len(argv) > 1 and argv[1][0].isdigit() else "1-10") if s <= 10])):
            out = raw / ("c%02d-%s.png" % (ch, kind))
            if only and kind not in only:
                continue
            if out.exists() and not redo:
                continue
            t0 = time.time()
            try:
                n = paint(prompt, ch * 104729 + sum(map(ord, kind)), 1024, 1024, out)
                painted.add(out.name)
                done += 1
                print("painted %s %d KB %.0fs" % (out.name, n // 1024, time.time() - t0), flush=True)
            except (RuntimeError, OSError, KeyError) as e:
                fail += 1
                print("FAILED %s: %s" % (out.name, e), flush=True)
        print("PAINTER ART done=%d failed=%d" % (done, fail), flush=True)
        prompts = {"c%02d-%s.png" % (ch, k): (ch, k, p) for ch, k, p in art_jobs(range(1, 11)) + people_jobs()}
        for again in range(3):
            r = subprocess.run([pack_python(), "-s", str(HERE / "art" / "art_pack19.py"), str(HERE / "art")], capture_output=True, text=True)
            print(r.stdout + r.stderr[-800:], flush=True)
            bad = [n for n in re.findall(r"^REJECT (\S+)", r.stdout, re.M) if n in painted]
            if not bad or again == 2:
                break
            for n in bad:   # a rejected picture is painted again from another seed, twice at most
                ch, kind, prompt = prompts[n]
                try:
                    paint(prompt, ch * 104729 + sum(map(ord, kind)) + 7717 * (again + 1), 1024, 1024, raw / n)
                    print("repainted", n, flush=True)
                except (RuntimeError, OSError, KeyError) as e:
                    print("FAILED %s: %s" % (n, e), flush=True)
        return 1 if fail or r.returncode else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
