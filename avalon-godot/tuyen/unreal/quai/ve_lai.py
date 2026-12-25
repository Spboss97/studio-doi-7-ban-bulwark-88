"""The four pictures of chup4.gd on one sheet, painted over by Z-Image so that all sides are the same animal.  python ve_lai.py DIR soi-0 coc_dam-0 [denoise=.5] [seed=7]
Writes DIR/<id>-ve.png (sheet) and DIR/<id>-<side>-ve.png, cut out along the old outline grown a little."""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from may_ve import Comfy, IN, OUT, n
SAY = {"soi": "a monstrous forest wolf, long shaggy wet green-grey fur in heavy clumps, bony pale snout with real teeth, wooden antlers of living branches with small green leaves, moss, ferns and orange mushrooms growing along its spine, ivy round its legs, clawed paws",
       "coc_dam": "a giant swamp toad monster, thick warty wet green skin with bumps and pores, pale wrinkled belly, wide mouth, amber eyes with slit pupils, wooden antlers of living branches with small green leaves, moss, grass and orange mushrooms growing on its back, webbed feet"}
SIDES = ("front", "left", "back", "right"); C = 768
def main():
    d = Path(sys.argv[1]); o = dict(a.split("=") for a in sys.argv[2:] if "=" in a); ids = [a for a in sys.argv[2:] if "=" not in a]; de = float(o.get("denoise", .5)); seed = int(o.get("seed", 7))
    with Comfy(d / "comfy-ve.txt") as c:
        for i in ids:
            W = Image.new("RGB", (2 * C, 2 * C), (92, 96, 102)); masks = {}
            for k, s in enumerate(SIDES): p = Image.open(d / f"{i}-{s}.png").convert("RGBA").resize((C, C), Image.LANCZOS); W.paste(p, (k % 2 * C, k // 2 * C), p); masks[s] = p.getchannel("A")
            W.save(IN / f"quai-{i}.png"); say = SAY[i.rsplit("-", 1)[0]]
            P = {"m": n("UNETLoader", unet_name="z_image_turbo_int8_convrot.safetensors", weight_dtype="default"), "t": n("CLIPLoader", clip_name="qwen_3_4b_fp8_mixed.safetensors", type="lumina2"), "v": n("VAELoader", vae_name="ae.safetensors"),
                 "s": n("ModelSamplingAuraFlow", model=["m", 0], shift=3.0), "i": n("LoadImage", image=f"quai-{i}.png"), "e": n("VAEEncode", pixels=["i", 0], vae=["v", 0]),
                 "p": n("CLIPTextEncode", clip=["t", 0], text=f"Character turnaround sheet for a AAA fantasy game, four views of the same creature on a plain grey background: front, left side, back, right side. {say}. Highly detailed realistic creature sculpt, physically based materials, soft even studio light, no cast shadow, sharp focus."), "z": n("ConditioningZeroOut", conditioning=["p", 0]),
                 "k": n("KSampler", model=["s", 0], positive=["p", 0], negative=["z", 0], latent_image=["e", 0], seed=seed, steps=int(o.get("steps", 14)), cfg=1.0, sampler_name="res_multistep", scheduler="simple", denoise=de), "d": n("VAEDecode", samples=["k", 0], vae=["v", 0]), "g": n("SaveImage", images=["d", 0], filename_prefix=f"quai/{i}")}
            r = c.run(P)
            if not r: continue
            f = r["g"]["images"][0]; im = Image.open(OUT / f["subfolder"] / f["filename"]).convert("RGB"); im.save(d / f"{i}-ve.png")
            for k, s in enumerate(SIDES):
                q = im.crop((k % 2 * C, k // 2 * C, k % 2 * C + C, k // 2 * C + C)); near = masks[s].point(lambda v: 255 * (v > 40)).filter(ImageFilter.MaxFilter(9)); a = np.asarray(q).astype(float); edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]); bg = np.median(edge, 0); far = np.abs(a - bg).max(-1); sure = np.asarray(masks[s].filter(ImageFilter.MinFilter(5))) > 200
                m = ((far > 16) | sure) & (np.asarray(near) > 0); al = Image.fromarray(np.uint8(m * 255)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.7)); q.putalpha(al); q.resize((1024, 1024), Image.LANCZOS).save(d / f"{i}-{s}-ve.png")
            print(i, "painted")
if __name__ == "__main__": main()
