"""The sounds and the music of the game, made on this PC. What is missing is made, what is there is left alone.

  python tuyen/am-thanh.py                    -> everything that is missing
  python tuyen/am-thanh.py xem                -> what is there and what is missing, nothing is made
  python tuyen/am-thanh.py tieng|canh|nhac    -> one kind only
  python tuyen/am-thanh.py NAME... [lai]      -> these (a beginning is enough: trum-01), "lai": anew with other seeds

tieng (effects)   Stable Audio 3 Small SFX, on ComfyUI. Several takes, the best is kept: it starts at once, is loud, ends in time.
canh  (places)    loops cut from the team's store, remvze/moodist (Pixabay Content License or CC0).
nhac  (music)     ACE-Step 1.5 turbo, on ComfyUI. The tail is laid over the head, so that it goes round without a seam.
Out: am/NAME.ogg and am/so.json (what was made, from what, and what still needs an ear)."""
import io, json, math, os, subprocess, sys, time, urllib.parse, urllib.request, zipfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "am"; NOTE = OUT / "so.json"; RATE = 44100; PORT = 8189
COMFY = Path(os.environ.get("COMFY", "E:/ComfyUI/ComfyUI_windows_portable")); LIB = Path(os.environ.get("AM_LIB", "E:/AI/am-thanh-lib"))
STORE = Path(os.environ.get("MOODIST", "C:/Users/PC/Documents/Codex/2026-12-20/new-chat/Relay/RelayStudio/.archives/remvze--moodist-11c0be2200116a3635880d600fd6953899cc51a3.zip"))

# ---------------------------------------------------------------- effects.  name: (what, longest seconds, how many different ones)
T = {}
for k, (gather, burst) in {
    "lua": ("fire being drawn in, a rising roar of flame", "a fireball explodes, deep burst of flame and crackle"), "bang": ("ice crystals growing fast, rising glassy crackle", "a big block of ice shatters into shards"),
    "set": ("electricity charging up, rising buzzing hum", "one lightning strike very close, sharp crack and boom"), "doc": ("thick poison bubbling up, gurgling", "a poison bubble bursts with a wet splash and acid hiss"),
    "bong": ("a dark whispering wind sucked inward, rising", "a dark magic burst, deep hollow whoosh with a low thump"), "thanh": ("a holy choir pad and shimmer rising", "a pillar of holy light strikes, bright bell and deep boom"),
    "mau": ("a wet heartbeat growing louder, rising dread", "a blood magic slash, wet slicing impact"), "gio": ("wind gathering, rising whoosh", "one strong blast of wind, short gust"),
    "la": ("roots and vines creaking and growing fast", "thorny roots burst out of the ground, wood cracking and dirt"), "da": ("stones grinding together, rising rumble", "a huge boulder smashes on stone ground, debris falling"),
    "hon": ("ghostly souls moaning, rising", "a ghost wails and vanishes, short airy burst"), "nuoc": ("a big wave of water drawing back, rising", "a heavy water splash, wave crashing"),
    "to": ("silk threads stretching tight, creaking", "a sticky web slaps and tightens, short snap"), "bun": ("thick mud bubbling and heaving", "a heavy splat of mud"),
    "am": ("a deep bronze bell humming, rising resonance", "a huge bronze bell struck once, deep ring"), "": ("magical energy charging, rising hum", "a magic impact, bright short burst")}.items():
    T["gom-" + (k or "phep")] = ("a spell gathers: " + gather, 1.1, 1); T["no-" + (k or "phep")] = ("a spell strikes: " + burst, 1.6, 2)
for k, what in {"thuong": "one quick spear thrust and swing, airy whoosh", "kiem": "a single fast sword whoosh", "nang": "one slow heavy swing of a great axe, deep whoosh", "dao": "two very quick dagger swishes", "cung": "a bow string released, twang and arrow flying off", "gay": "a wooden staff swish with a faint magic shimmer", "tay": "a fast punch through the air, small whoosh"}.items(): T["vung-" + k] = (what, 0.55, 3)
for k, what in {"thit": "a blade cuts into flesh and fur, short thud with a slice", "giap": "a blade strikes plate armour, short metal clang", "xuong": "a blow on dry bones, short crack and rattle", "da": "a metal blade strikes stone, short chip and spark", "linh": "a blade passes through a ghost, soft airy cut with a cold shimmer", "nang": "one very heavy critical hit, deep crunch"}.items(): T["trung-" + k] = (what, 0.5, 3)
for k, (cry, hurt, die) in {
    "soi": ("a wolf snarls and growls threateningly", "a wolf yelps once in pain", "a wolf whimpers and falls to the ground"), "linh_khien": ("an armoured undead soldier grunts, shield knocked on", "a man in armour grunts in pain, metal rattle", "a man in heavy armour collapses, armour clatter"),
    "cung_gai": ("a creature of wood and thorns creaks and hisses", "wood cracks, a short creaking groan", "a wooden creature breaks apart, branches falling"), "hon_lanh": ("a cold ghost sighs and moans softly", "a ghost shrieks briefly", "a ghost fades away with a long sigh"),
    "tu_si_suong": ("a monk murmurs a dark prayer, low voice, no words", "an old man gasps in pain", "an old man exhales and robes fall to the floor"), "qua_sat": ("an iron crow caws harshly, metallic", "a crow squawks in pain", "a crow falls with flapping wings and a metal clank"),
    "linh_xuong": ("a skeleton rattles its bones and jaw", "bones rattle, one sharp crack", "a skeleton falls apart, many bones scatter on stone"), "coc_dam": ("a giant toad croaks deep and wet", "a giant toad croaks in pain, squelch", "a giant toad collapses with a wet splat"),
    "doi_do": ("a giant bat screeches and flaps", "a bat squeals in pain", "a bat squeals and falls, wings flapping, thud"), "ky_si": ("a dark knight's deep growl inside a helmet", "a knight grunts, armour hit", "a knight in plate armour falls to his knees and collapses, clatter"),
    "dom_lua": ("a living flame crackles and hisses angrily", "a flame sputters", "a fire is put out, long steam hiss"), "nhen_dem": ("a giant spider chitters and clicks", "a giant spider screeches briefly", "a giant spider dies, legs curling, chitter fading")}.items():
    T["keu-" + k] = (cry, 1.2, 2); T["dau-" + k] = (hurt, 0.6, 2); T["chet-" + k] = (die, 1.5, 1)
for n, (roar, turn, die) in {
    1: ("a giant ghostly stag bellows, deep and mournful, antlers creaking", "a giant stag roars in fury, wood and stone breaking", "a giant stag groans and falls, gravestones tumbling"),
    2: ("a giant old ferryman groans like a creaking ship under water", "a drowned giant roars, water surging and wood splitting", "an old ship breaks and sinks, long groan and bubbles"),
    3: ("a stone knight roars, deep and grinding like moving rocks", "a stone giant roars while rocks crack and burn", "a stone giant crumbles into rubble"),
    4: ("a giant sea serpent hisses and roars", "a giant serpent screams in rage, scales rattling, venom spitting", "a giant serpent screeches, writhes and falls heavily"),
    5: ("a deep evil priest laughs slowly in a cathedral", "a demon priest howls, church bells clashing", "a man screams, a heavy bell falls and rings out"),
    6: ("an ice queen exhales, a cold high eerie voice, ice crackling", "an ice queen screams, glass and ice shattering", "ice slowly breaks and falls, a woman's fading sigh"),
    7: ("a giant blacksmith roars, furnace blast and electric buzz", "a giant roars, furnace explodes, thunder", "a machine and a giant wind down, steam release, heavy metal falls"),
    8: ("a flock of crows and a dark knight's hollow roar", "a huge murder of crows screams, dark roar", "crows scatter, many wings, one deep breath"),
    9: ("a huge dragon roars, deep and terrifying", "a dragon roars with maximum rage, fire bursting out", "a dragon's last roar fades, enormous body falls, embers crackle"),
    10: ("a dead king speaks one deep wordless growl, echoing in a throne hall", "a king of the dead roars, nine bells clash at once", "a king exhales, his crown falls and rolls on stone, then silence")}.items():
    T["gam-%02d" % n] = (roar, 2.6, 1); T["doi-%02d" % n] = (turn, 3.2, 1); T["chet-%02d" % n] = (die, 4.0, 1)
for k, what in {"co": "one footstep on grass", "dat": "one footstep on dry dirt and gravel", "da": "one boot step on stone", "go": "one footstep on a wooden bridge", "tuyet": "one footstep in deep snow, crunch", "nuoc": "one footstep in shallow water, small splash"}.items(): T["chan-" + k] = (what, 0.35, 4)
T.update({
    "cai-dau": ("a young man grunts in pain, short", 0.5, 3), "cai-guc": ("a man groans, drops a spear and collapses on the ground", 2.2, 1), "cai-luot": ("a quick cloak whoosh, someone dashing past", 0.5, 2), "cai-uong": ("uncorking a small glass bottle and one gulp", 1.0, 1), "cai-chuong": ("a hand bell rung once, clear, warm and long ringing", 2.6, 2), "cai-het": ("a tired short breath, exhausted", 0.6, 1), "cai-day": ("a man gets up with a breath, clothes and metal rustle", 1.4, 1),
    "nhat": ("picking up a small item, cloth and light clink", 0.4, 2), "vang": ("a few gold coins dropping into a pouch, bright jingle", 0.7, 2), "bao": ("a rare treasure appears, magical rising sparkle", 1.6, 1), "mac": ("putting on armour, leather strap and buckle", 0.7, 2), "ren": ("a blacksmith hammer strikes an anvil twice, ringing", 1.4, 1), "ruong": ("an old wooden treasure chest opens, hinge creak and latch", 1.2, 1), "khoa": ("rattling a locked chest, it does not open", 0.7, 1), "vo": ("a wooden barrel smashed to pieces", 0.9, 2),
    "cap": ("a heroic success chime, rising bells", 1.8, 1), "bi-mat": ("a mysterious discovery chime, three soft notes", 1.6, 1), "ky-uc": ("a distant bell reversed, a memory returning, dreamy", 2.6, 1), "nut": ("one soft wooden click", 0.15, 1), "tui": ("a leather bag opens", 0.5, 1), "tui-dong": ("a leather bag closes with a buckle", 0.5, 1), "noi": ("one soft page turn", 0.4, 2),
    "sam": ("one rolling thunder clap, distant and deep", 4.0, 3)})
END = ", clean close recording, isolated, no music, no speech, no background noise"

# ---------------------------------------------------------------- places. name: (the store's sound, seconds from the start that are skipped)
P = {k: v for k, v in [q.split("=") for q in "chim=animals/birds de=animals/crickets ech=animals/frog qua=animals/crows cu=animals/owl hai-au=animals/seagulls soi=animals/wolf lua=nature/campfire giot=nature/droplets gio-hu=nature/howling-wind gio=nature/wind gio-cay=nature/wind-in-trees song=nature/river thac=nature/waterfall bien=nature/waves rung=nature/jungle nha-tho=places/church lang=places/night-village den=places/temple duoi-nuoc=places/underwater mua-to=rain/heavy-rain mua=rain/light-rain mua-la=rain/rain-on-leaves soi-suc=things/boiling-water bot=things/bubbles chuong-gio=things/wind-chimes bat=things/singing-bowl thuyen=transport/rowing-boat ga=animals/chickens ong=animals/beehive go-kien=animals/woodpecker cho=places/crowded-bar mua-leu=rain/rain-on-tent buom=transport/sailboat".split()]}

# ---------------------------------------------------------------- music. name: (tags, beats a minute, key, seconds)
BASE = "instrumental, dark fantasy RPG game soundtrack, medieval, high quality orchestral recording, "
OWN = [f"nhac-{k}-{i:02d}" for k in ("co", "ai") for i in range(1, 21)] + ["canh-pho-ngay", "canh-pho-dem", "canh-xom-ngay", "canh-xom-dem", "chuong-pho", "bua-1", "bua-2", "bua-3", "vo-ngua-1", "vo-ngua-2", "rao-1", "rao-2", "rao-3", "sam-4", "sam-5"]      # not made here: nhac-co.py, nhac-ai.py, tieng-pho.py and nen-tran.py (canh-, sam-, nhac-danh-, nhac-trum-) lay them there, and they are in the repository. Bosses, elites and elements: tieng-trum.py, am/trum/; what is made here goes before it
M = {
    "menu": ("slow, melancholic, solo cello and soft low choir, one distant bell, vast and lonely, main theme", 66, "D minor", 100),
    "nen-01": ("burned fields at dawn, sad solo fiddle, low strings, sparse harp, quiet exploration", 72, "A minor", 100), "nen-02": ("old enchanted forest, wooden flute, harp, soft hand drum, mysterious and calm", 84, "E minor", 100), "nen-03": ("foggy swamp graves, bass clarinet, plucked low strings, eerie ambience, slow", 64, "C minor", 100),
    "nen-04": ("red copper mines, hammered dulcimer, frame drum, low brass drone, steady walking pace", 90, "D minor", 100), "nen-05": ("abandoned abbey, pipe organ very soft, male gregorian choir hum, solemn", 60, "G minor", 100), "nen-06": ("black river at night, deep cello, water-like harp arpeggios, lonely boat song", 70, "B minor", 100),
    "nen-07": ("ruined castle ramparts, muted horns, snare far away, noble and tired", 80, "F minor", 100), "nen-08": ("frozen mountain pass, glass harmonica, high strings, cold wind, fragile celesta", 66, "F# minor", 100), "nen-09": ("ash and lava land, low taiko, duduk solo, dark drone, danger", 76, "C# minor", 100),
    "nen-10": ("shining lake of Avalon, celestial harp, female choir vowels, hopeful but sad", 74, "D major", 100), "nen-11": ("the tower of a nameless king above the sea, slow tolling bell, deep choir, dread", 56, "D minor", 100), "nen-12": ("warm fishing village by the sea, nylon guitar, accordion, light whistle, peaceful childhood home", 96, "G major", 100),
    "danh-1": ("combat music, driving hand drums, urgent strings ostinato, fiddle", 132, "A minor", 70), "danh-2": ("combat music, taiko and low brass, aggressive staccato strings", 140, "D minor", 70), "danh-3": ("combat music, fast war drums, choir stabs, relentless strings", 148, "C minor", 70),
    "ky-uc": ("a lost memory returns, music box and soft piano, a child's lullaby, tender", 70, "G major", 50), "thang": ("short solemn victory, strings swell and one bell, relief not triumph", 80, "D major", 24)}
for n, (what, bpm, key) in {
    1: ("ghost stag of the graves, tribal drums, antler rattles, haunting flute, wild strings", 136, "E minor"), 2: ("the drowned ferryman, heavy waltz like rolling waves, low choir, creaking contrabass", 126, "B minor"), 3: ("the stone knight, massive slow brass, stone hits, marching drums", 120, "F minor"),
    4: ("serpent of the deep lake, snake-like oboe, fast tabla, hissing percussion", 144, "C minor"), 5: ("the red abbot, furious pipe organ, latin-like choir vowels, church bells", 138, "G minor"), 6: ("queen of mist and ice, icy celesta, high tense violins, waltz of glass", 132, "F# minor"),
    7: ("the thunder smith, anvil hits as percussion, industrial taiko, heavy brass", 140, "D minor"), 8: ("the crow knight, dark fast strings, solo violin, wings-like tremolo, tragic", 142, "A minor"), 9: ("the ash dragon, colossal taiko, full choir, roaring brass", 146, "C# minor"), 10: ("the king without a name, nine bells, vast choir, tragic full orchestra", 134, "D minor")}.items():
    M["trum-%02d" % n] = ("epic boss battle, " + what, bpm, key, 100); M["trum-%02d-2" % n] = ("epic boss battle second phase, much more intense, faster, louder, full choir and double drums, desperate, " + what, bpm + 14, key, 100)


def call(path, body=None, timeout=60):
    r = urllib.request.Request("http://127.0.0.1:%d%s" % (PORT, path), json.dumps(body).encode() if body is not None else None, {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as f: d = f.read()
    return json.loads(d) if d[:1] in b"{[" else d


def server():
    try: call("/queue", timeout=2); return None
    except OSError: pass
    log = open(LIB.parent / "comfy-am.txt", "w"); c = subprocess.Popen([str(COMFY / "python_embeded/python.exe"), "-s", str(COMFY / "ComfyUI/main.py"), "--port", str(PORT), "--disable-auto-launch"], cwd=COMFY, stdout=log, stderr=log)
    for _ in range(90):
        time.sleep(1)
        try: call("/queue", timeout=2); return c
        except OSError:
            if c.poll() is not None: break
    raise SystemExit("ComfyUI does not start, see comfy-am.txt beside the game")


def run(flow): return fetch(send(flow))
def send(flow):
    try: return call("/prompt", {"prompt": flow, "client_id": "am-thanh"})["prompt_id"]
    except urllib.error.HTTPError as e: raise RuntimeError(e.read().decode()[:600])
def fetch(pid):
    end = time.time() + float(os.environ.get("CHO", 400))
    while time.time() < end:
        time.sleep(0.25 if "CHO" not in os.environ else 2); h = call("/history/" + pid).get(pid)
        if not h: continue
        if h.get("status", {}).get("status_str") == "error": raise RuntimeError(json.dumps(h["status"].get("messages", []))[-500:])
        for o in h.get("outputs", {}).values():
            for a in o.get("audio", []): return decode(call("/view?" + urllib.parse.urlencode({k: a[k] for k in ("filename", "subfolder", "type")})))
    raise RuntimeError("no sound came")


def decode(data, ch=2):      # -> samples, channels
    import av
    with av.open(io.BytesIO(data)) as f:
        r = av.AudioResampler(format="flt", layout="stereo", rate=RATE); return np.concatenate([p.to_ndarray().reshape(-1, 2) for fr in f.decode(audio=0) for p in r.resample(fr)])


def end_of(tags): return {"8": {"class_type": "SaveAudio", "inputs": {"audio": ["7", 0], "filename_prefix": "avalon/" + tags}}}


def effect(text, seed, sec):
    return run({"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "stable_audio_3_small_sfx.safetensors"}}, "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "t5gemma_b_b_ul2.safetensors", "type": "stable_audio", "device": "default"}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": text}}, "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ""}}, "5": {"class_type": "EmptyLatentAudio", "inputs": {"seconds": sec, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0], "seed": seed, "steps": 8, "cfg": 1, "sampler_name": "lcm", "scheduler": "simple", "denoise": 1}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}}, **end_of("tieng")}).mean(1)


def music(tags, bpm, key, sec, seed):
    return run({"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "ace_step_1.5_turbo_aio.safetensors"}},
        "2": {"class_type": "TextEncodeAceStepAudio1.5", "inputs": {"clip": ["1", 1], "tags": BASE + tags, "lyrics": "[Instrumental]", "seed": seed, "bpm": bpm, "duration": float(sec), "timesignature": "4", "language": "en", "keyscale": key, "generate_audio_codes": True, "cfg_scale": 2.0, "temperature": 0.85, "top_p": 0.9, "top_k": 0, "min_p": 0.0}},
        "3": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["2", 0]}}, "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}}, "5": {"class_type": "EmptyAceStep1.5LatentAudio", "inputs": {"seconds": float(sec), "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["5", 0], "seed": seed, "steps": 8, "cfg": 1, "sampler_name": "euler", "scheduler": "simple", "denoise": 1}},
        "7": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}}, **end_of("nhac")})


def cut(x, longest):      # the first sound in x, from its start to its natural end
    w = RATE // 200; peak = float(np.abs(x).max()) if len(x) else 0.0
    if peak < 0.02: return None, -9.0
    env = np.sqrt(np.convolve(x * x, np.ones(w) / w, "same"))[::w]; loud = np.nonzero(env > env.max() * 0.10)[0]; a = max(0, int(loud[0]) - 1); b = min(len(env), a + int(longest * RATE / w))
    tail = np.nonzero(env[a:b] > env.max() * 0.02)[0]; b = a + int(tail[-1]) + 1; inside = float((env[a:b] ** 2).sum() / (env ** 2).sum()); rise = (int(np.argmax(env[a:b])) + 1) * 0.005; still = float(env[max(a, b - 4):b].mean() / env.max())
    y = x[a * w:b * w].astype(np.float32).copy(); f = min(len(y) // 3, int(RATE * max(0.06, longest * 0.12))); y[-f:] *= np.linspace(1, 0, f) ** 2; y[:w // 2] *= np.linspace(0, 1, w // 2)
    return y, inside + float(env[a:b].max() / env.max()) - still - max(0.0, rise - longest * 0.45) - (1.0 if len(y) < RATE * 0.06 else 0.0)


def level(x, want=-18.0, top=0.89):      # equally loud to the ear: mean of the louder half, never over the top
    m = x if x.ndim == 1 else x.mean(1); w = 2205; e = np.sort([float((m[i:i + w] ** 2).mean()) for i in range(0, max(1, len(m) - w + 1), w)]); r = math.sqrt(max(1e-10, float(np.mean(e[len(e) // 2:])))); return x * min(10 ** (want / 20) / r, top / max(1e-6, float(np.abs(x).max())))


def ring(x, sec, over):      # goes round: the tail is laid over the head
    n, f = int(RATE * sec), int(RATE * over); n = min(n, len(x) - f); k = np.linspace(0, 1, f, dtype=np.float32).reshape(-1, *[1] * (x.ndim - 1)); return np.concatenate([x[:f] * np.sqrt(k) + x[n:n + f] * np.sqrt(1 - k), x[f:n]])


def write(name, y, q):
    try: import soundfile as sf
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target", str(LIB), "--no-deps", "soundfile"], check=True); sys.path.insert(0, str(LIB)); import soundfile as sf
    t = OUT / (name + ".tmp")
    with sf.SoundFile(str(t), "w", RATE, 1 if y.ndim == 1 else 2, format="OGG", subtype="VORBIS", compression_level=1 - q) as f:
        for i in range(0, len(y), 8192): f.write(y[i:i + 8192])      # in small pieces: the library falls over a long one
    os.replace(t, OUT / (name + ".ogg"))


def names(): return {**{k + ("-%d" % (i + 1) if v[2] > 1 else ""): ("tieng", k) for k, v in T.items() for i in range(v[2])}, **{"canh-" + k: ("canh", k) for k in P}, **{"nhac-" + k: ("nhac", k) for k in M}}


def main(a):
    OUT.mkdir(exist_ok=True); sys.path.insert(0, str(LIB)); all_ = names(); note = json.loads(NOTE.read_text("utf8")) if NOTE.exists() else {}; again = "lai" in a; want = [q for q in a if q not in ["lai", "xem"]]
    pick = [n for n, (kind, _k) in all_.items() if not want or any(q == kind or n.startswith(q) for q in want)]; todo = [n for n in pick if again or not (OUT / (n + ".ogg")).exists()]
    print("%d sounds in all, %d asked for, %d to make" % (len(all_), len(pick), len(todo)), flush=True)
    if "xem" in a: print(" ".join(todo)); return 0
    c = server() if any(all_[n][0] != "canh" for n in todo) else None; bad = []; t0 = time.time()
    try:
        for n in sorted(todo, key=lambda q: ["canh", "tieng", "nhac"].index(all_[q][0])):
            kind, k = all_[n]; t = time.time(); tries = note.get(n, {}).get("lan", 0) + 1 if again else 1; seed = sum(ord(q) * (i + 7) for i, q in enumerate(n)) + 100000 * tries
            try:
                if kind == "tieng":
                    best = max((cut(effect(T[k][0] + END, seed + 1000 * j, max(2.0, T[k][1] + 0.8)), T[k][1]) for j in range(4)), key=lambda q: q[1])
                    if best[1] < 0.8: raise RuntimeError("no usable take (%.2f)" % best[1])
                    y = level(best[0], -16.0); note[n] = {"lan": tries, "diem": round(best[1], 2)}; q = 0.5
                elif kind == "canh":
                    with zipfile.ZipFile(STORE) as z: x = decode(z.read(next(e for e in z.namelist() if e.endswith("public/sounds/%s.mp3" % P[k]))))
                    x = np.tile(x, (int(33 * RATE / max(1, len(x))) + 1, 1)) if len(x) < 33 * RATE else x; y = level(ring(x, 30, 2.5), -24.0); note[n] = {"tu": P[k]}; q = 0.35
                else:
                    x = music(*M[k], seed); s = np.sqrt((x.mean(1)[:len(x) // 4410 * 4410].reshape(-1, 4410) ** 2).mean(1)); on = np.nonzero(s > s.max() * 0.03)[0]; x = x[on[0] * 4410:(on[-1] + 1) * 4410]
                    if len(x) < 0.6 * M[k][3] * RATE: raise RuntimeError("only %.0f s of music" % (len(x) / RATE))
                    y = level(x if k == "thang" else ring(x, 1e6, 3.0), -20.0); note[n] = {"lan": tries, "lang": round(float((s < s.max() * 0.03).mean()), 2)}; q = 0.55
                write(n, y.astype(np.float32), q); note[n]["giay"] = round(len(y) / RATE, 2); print("%-22s %6.2f s  made in %4.1f s" % (n, len(y) / RATE, time.time() - t), flush=True)
            except (RuntimeError, OSError, StopIteration) as e: bad.append(n); print("FAIL", n, str(e)[:400], flush=True)
            NOTE.write_text(json.dumps(note, indent=0, ensure_ascii=False, sort_keys=True), "utf8")
            if len(bad) > 5: print("too many faults, stopped"); break
            if time.time() - t0 > float(os.environ.get("TOI_DA", 520)): print("time is up, call me again"); break
    finally:
        if c: c.terminate()
    print("DONE, %d bad: %s" % (len(bad), " ".join(bad))); return 1 if bad else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
