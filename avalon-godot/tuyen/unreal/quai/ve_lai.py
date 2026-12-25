"""The four pictures of chup4.gd on one sheet, painted over by Z-Image so that all sides are the same animal.  python ve_lai.py DIR soi-0 coc_dam-0 [denoise=.5] [seed=7]
Writes DIR/<id>-ve.png (sheet) and DIR/<id>-<side>-ve.png, cut out along the old outline grown a little."""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from may_ve import Comfy, IN, OUT, n
SAY = {"soi": ("monstrous forest wolf with long shaggy wet dark green-grey fur in heavy natural clumps, bony pale snout with real teeth, amber eyes, wooden antlers of living branches with a few small green leaves, a line of moss and a few orange mushrooms along the spine, clawed paws", "bushy tail towards the viewer, hind legs, haunches, back of the ears and the antlers"),
       "coc_dam": ("giant swamp toad monster with thick warty wet green skin, pores and bumps, pale wrinkled belly, wide mouth, amber eyes with slit pupils, wooden antlers of living branches with a few small green leaves, moss, grass and a few orange mushrooms on its back, webbed feet", "smooth round warty green rump and back, grass and mushrooms on top, two folded hind legs at the sides, back of the antlers")}
SIDES = ("front", "left", "right", "back"); C = 768; GREY = (92, 96, 102)
LOOK = "Highly detailed realistic creature sculpt, clean readable large shapes, natural anatomy, physically based materials, soft even studio light, plain grey background, no cast shadow, sharp focus."
def main():
    d = Path(sys.argv[1]); o = dict(a.split("=") for a in sys.argv[2:] if "=" in a); ids = [a for a in sys.argv[2:] if "=" not in a]; seed = int(o.get("seed", 7))
    with Comfy(d / "comfy-ve.txt") as c:
        for i in ids:
            only = o.get("only")      # only=sau: the rear alone anew, the rest stays
            pic = {s: Image.open(d / f"{i}-{s}.png").convert("RGBA") for s in SIDES}; masks = {s: p.getchannel("A").resize((C, C), Image.LANCZOS) for s, p in pic.items()}; say, rear = SAY[i.rsplit("-", 1)[0]]; done = {}
            # front and both sides on one sheet, to be the same animal; the rear by itself, or it is given a second face
            for part, cells, text, de in (("ba", SIDES[:3], f"Character turnaround sheet for a AAA fantasy game, three views of the same creature: front view, left side view, right side view. {say}. {LOOK}", o.get("denoise", ".45")), ("sau", SIDES[3:], f"Rear view of a creature seen from directly behind, walking away from the viewer, its face is not visible, no eyes, no mouth: {rear}. The creature is a {say.split(',')[0]}. {LOOK}", o.get("rear", ".42"))):
                if only and part != only: continue
                k = C if part == "ba" else 1024; W = Image.new("RGB", (k * len(cells), k), GREY)
                for j, s in enumerate(cells): p = pic[s].resize((k, k), Image.LANCZOS); W.paste(p, (j * k, 0), p)
                W.save(IN / f"quai-{i}-{part}.png")
                P = {"m": n("UNETLoader", unet_name="z_image_turbo_int8_convrot.safetensors", weight_dtype="default"), "t": n("CLIPLoader", clip_name="qwen_3_4b_fp8_mixed.safetensors", type="lumina2"), "v": n("VAELoader", vae_name="ae.safetensors"),
                     "s": n("ModelSamplingAuraFlow", model=["m", 0], shift=3.0), "i": n("LoadImage", image=f"quai-{i}-{part}.png"), "e": n("VAEEncode", pixels=["i", 0], vae=["v", 0]), "p": n("CLIPTextEncode", clip=["t", 0], text=text), "z": n("ConditioningZeroOut", conditioning=["p", 0]),
                     "k": n("KSampler", model=["s", 0], positive=["p", 0], negative=["z", 0], latent_image=["e", 0], seed=seed, steps=int(o.get("steps", 16)), cfg=1.0, sampler_name="res_multistep", scheduler="simple", denoise=float(de)), "d": n("VAEDecode", samples=["k", 0], vae=["v", 0]), "g": n("SaveImage", images=["d", 0], filename_prefix=f"quai/{i}-{part}")}
                f = c.run(P)["g"]["images"][0]; im = Image.open(OUT / f["subfolder"] / f["filename"]).convert("RGB")
                for j, s in enumerate(cells): done[s] = im.crop((j * k, 0, j * k + k, k)).resize((C, C), Image.LANCZOS)
            W = Image.new("RGB", (4 * C, 2 * C))
            for j, s in enumerate(SIDES):
                if s not in done: continue
                q = done[s]; near = masks[s].point(lambda v: 255 * (v > 40)).filter(ImageFilter.MaxFilter(9)); a = np.asarray(q).astype(float); edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]); far = np.abs(a - np.median(edge, 0)).max(-1); sure = np.asarray(masks[s].filter(ImageFilter.MinFilter(5))) > 200
                m = ((far > 16) | sure) & (np.asarray(near) > 0); al = Image.fromarray(np.uint8(m * 255)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.7)); W.paste(q, (j * C, 0)); q = q.copy(); q.putalpha(al); W.paste(q, (j * C, C), q); q.resize((1024, 1024), Image.LANCZOS).save(d / f"{i}-{s}-ve.png")
            W.resize((2 * C, C)).save(d / f"{i}-ve.png"); print(i, "painted")
if __name__ == "__main__": main()
