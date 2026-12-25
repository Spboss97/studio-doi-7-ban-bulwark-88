"""Four pictures -> a closed body with colour, roughness, metal, shade and normal maps (Pixal3D + Trellis 2, all in ComfyUI's own nodes).  python dung_hinh.py DIR soi-0 [seed=42] [tris=150000] [tex=2048] [tail=-ve]"""
import shutil, sys
from pathlib import Path
from PIL import Image
from may_ve import Comfy, IN, OUT, n
SIDES = ("front", "left", "back", "right")
def main():
    d = Path(sys.argv[1]); o = dict(a.split("=") for a in sys.argv[2:] if "=" in a); ids = [a for a in sys.argv[2:] if "=" not in a]; seed = int(o.get("seed", 42)); tris = int(o.get("tris", 150000)); tex = int(o.get("tex", 2048)); tail = o.get("tail", "-ve")
    KS = lambda m, c, l, st, cfg, sch: n("KSampler", model=m, positive=[c, 0], negative=[c, 1], latent_image=l, seed=seed, steps=st, cfg=cfg, sampler_name="euler", scheduler=sch, denoise=1.0)
    with Comfy(d / "comfy-dung.txt") as c:
        if "hoi" in o: [print(k, c.info[k]["input"]) for k in ("RemeshMesh", "DecimateMesh", "MeshSmoothNormals", "SaveGLB")]; return
        for i in ids:
            for s in SIDES: shutil.copy(d / f"{i}-{s}{tail}.png", IN / f"quai-{i}-{s}.png")
            if o.get("mirror", "1") == "1": Image.open(d / f"{i}-left{tail}.png").transpose(Image.FLIP_LEFT_RIGHT).save(IN / f"quai-{i}-right.png")      # both sides of the head must agree
            P = {"m": n("UNETLoader", unet_name="pixal3d_multiview_int8_convrot.safetensors", weight_dtype="default"), "cv": n("CLIPVisionLoader", clip_name="dino_v3_L_naf_fp32.safetensors"), "vs": n("VAELoader", vae_name="trellis_2_shape_vae_bf16.safetensors"), "vt": n("VAELoader", vae_name="trellis_2_texture_vae_bf16.safetensors")}
            for s in SIDES: P["i" + s] = n("LoadImage", image=f"quai-{i}-{s}.png"); P["j" + s] = n("JoinImageWithAlpha", image=["i" + s, 0], alpha=["i" + s, 1])
            P.update({"c": n("Pixal3DMultiViewConditioning", clip_vision_model=["cv", 0], fov=20.0, **{s: ["j" + s, 0] for s in SIDES}),
                "o1": n("CFGOverride", model=["m", 0], cfg=1.0, start_percent=.667, end_percent=1.0), "r1": n("RescaleCFG", model=["o1", 0], multiplier=.7), "s1": n("ModelSamplingSD3", model=["r1", 0], shift=5.0), "o2": n("CFGOverride", model=["m", 0], cfg=1.0, start_percent=.769, end_percent=1.0), "r2": n("RescaleCFG", model=["o2", 0], multiplier=.5),
                "e": n("EmptyTrellis2LatentStructure", batch_size=1), "k1": KS(["s1", 0], "c", ["e", 0], 12, 7.5, "normal"), "v1": n("VaeDecodeStructureTrellis2", samples=["k1", 0], vae=["vs", 0], resolution="32"), "a": n("Trellis2ShapeStage", positive=["c", 0], negative=["c", 1], voxel=["v1", 0]), "k2": KS(["r2", 0], "a", ["a", 2], 20, 7.5, "normal"),
                "u": n("Trellis2UpsampleStage", positive=["a", 0], negative=["a", 1], shape_latent=["k2", 0], vae=["vs", 0], target_resolution=o.get("res", "1024")), "k3": KS(["r2", 0], "u", ["u", 2], 12, 7.5, "simple"), "vm": n("VaeDecodeShapeTrellis", samples=["k3", 0], vae=["vs", 0]), "t": n("Trellis2TextureStage", positive=["u", 0], negative=["u", 1], shape_latent=["k3", 0]), "k4": KS(["m", 0], "t", ["t", 2], 12, 1.0, "normal"), "vc": n("VaeDecodeTextureTrellis", samples=["k4", 0], vae=["vt", 0], shape_subdivides=["vm", 1]),
                "rm": n("RemeshMesh", mesh=["vm", 0], resolution=768, sign_mode="solid", band=1.0, project_back=0.0, fix_poles=False, smooth_iters=3, drop_small_components=.01, precluster_max_verts=20000000, **{"sign_mode.fill": 20.0, "sign_mode.qef": False}), "dm": n("DecimateMesh", mesh=["rm", 0], target_face_count=tris, placement_mode="midpoint"), "sn": n("MeshSmoothNormals", mesh=["dm", 0], crease_angle=180.0), "uw": n("UnwrapMesh", mesh=["sn", 0], segmenter="pec", resolution=tex, padding=4, weld_distance=0.0),
                "hn": n("MeshSmoothNormals", mesh=["vm", 0], crease_angle=180.0), "bc": n("BakeTextureFromVoxel", mesh=["uw", 0], voxel_colors=["vc", 0], texture_size=tex, reference_mesh=["vm", 0]), "bn": n("BakeNormalMapFromMesh", low_poly=["uw", 0], high_poly=["hn", 0], resolution=tex, cage_distance=.02, ignore_backfaces=True), "ao": n("BakeAmbientOcclusion", low_poly=["uw", 0], high_poly=["hn", 0], resolution=1024, samples=48, max_distance=.4, strength=1.0, bias=.01),
                "ap": n("ApplyTextureToMesh", mesh=["uw", 0], base_color=["bc", 0], metallic=["bc", 1], roughness=["bc", 2], occlusion=["ao", 0], normal_map=["bn", 0]), "g": n("SaveGLB", mesh=["ap", 0], filename_prefix=f"quai/{i}")})
            r = c.run(P, int(o.get("most", 540)))
            if r: f = sorted((OUT / "quai").glob(f"{i}_*.glb"))[-1]; shutil.copy(f, d / f"{i}.glb"); print(i, "built", f.name, f.stat().st_size >> 20, "MB")
if __name__ == "__main__": main()
