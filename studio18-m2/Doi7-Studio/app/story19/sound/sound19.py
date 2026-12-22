"""Sound (P22's ambience job): each chapter's background sounds, taken from the team's repo store
(remvze/moodist: code MIT, sounds Pixabay Content License or CC0), cut into short seamless loops.

  python sound19.py [MOODIST_ZIP]      -> story19/sound/amb-<name>.mp3 + sound.json

Needs PyAV (the ComfyUI portable python has it). Effects (hits, swings, coins) are made in the page by Tone.js.
"""
import io, json, sys, zipfile
from pathlib import Path
import av
import numpy as np

HERE = Path(__file__).resolve().parent
STORE = Path(r"C:\Users\PC\Documents\Codex\2026-12-20\new-chat\Relay\RelayStudio\.archives\remvze--moodist-11c0be2200116a3635880d600fd6953899cc51a3.zip")
RATE, SECONDS, FADE = 22050, 24, 2.0
# chapter feature -> the sounds of that place (two layers)
PLACES = {
    "cracks": ["nature/campfire", "animals/crows"], "stream": ["animals/birds", "nature/river"],
    "swamp": ["animals/frog", "animals/crickets"], "rails": ["nature/droplets", "nature/wind"],
    "graves": ["places/church", "nature/howling-wind"], "river": ["nature/waves", "animals/seagulls"],
    "ramparts": ["nature/howling-wind", "animals/crows"], "ice": ["nature/howling-wind", "nature/wind"],
    "lava": ["things/boiling-water", "nature/campfire"], "lake": ["nature/waves", "things/wind-chimes"],
}


def decode(data):
    with av.open(io.BytesIO(data)) as f:
        res = av.AudioResampler(format="flt", layout="mono", rate=RATE)
        out = [p.to_ndarray().reshape(-1) for fr in f.decode(audio=0) for p in res.resample(fr)]
    return np.concatenate(out) if out else np.zeros(0, np.float32)


def loop(x):
    n, f = int(RATE * SECONDS), int(RATE * FADE)
    if len(x) < n + f:
        x = np.tile(x, (n + f) // max(1, len(x)) + 1)
    x = x[:n + f].astype(np.float32)
    ramp = np.linspace(0, 1, f, dtype=np.float32)
    head = x[:f] * ramp + x[n:n + f] * (1 - ramp)      # the tail fades into the head, so the loop has no seam
    y = np.concatenate([head, x[f:n]])
    peak = float(np.abs(y).max()) or 1.0
    return y * (0.7 / peak)


def encode(y, path):
    with av.open(str(path), "w", format="mp3") as f:
        s = f.add_stream("libmp3lame", rate=RATE)
        s.layout = "mono"; s.bit_rate = 48000
        fr = av.AudioFrame.from_ndarray(y.reshape(1, -1), format="flt", layout="mono"); fr.sample_rate = RATE
        for pkt in s.encode(fr):
            f.mux(pkt)
        for pkt in s.encode(None):
            f.mux(pkt)


def main(argv):
    store = Path(argv[0]) if argv else STORE
    out = HERE
    names = sorted({n for v in PLACES.values() for n in v})
    made, bad = {}, []
    with zipfile.ZipFile(store) as z:
        index = {e.split("public/sounds/", 1)[1][:-4]: e for e in z.namelist() if "public/sounds/" in e and e.endswith(".mp3")}
        for n in names:
            if n not in index:
                bad.append(n + ": not in the store"); continue
            y = loop(decode(z.read(index[n])))
            name = "amb-" + n.split("/")[1] + ".mp3"
            encode(y, out / name)
            made[n] = name
            print("made", name, (out / name).stat().st_size // 1024, "KB")
    places = {k: [made[n] for n in v if n in made] for k, v in PLACES.items()}
    (out / "sound.json").write_text(json.dumps({"places": places, "source": "remvze/moodist (sounds: Pixabay Content License / CC0)"}, indent=1), encoding="utf8")
    for b in bad:
        print("MISSING", b)
    print("SOUND %d loops, %d missing" % (len(made), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
