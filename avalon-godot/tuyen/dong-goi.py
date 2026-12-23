"""Packs the game into one file for Windows: ban-choi/Avalon.exe. python dong-goi.py [folder for the packing kit]
The kit is Godot's own (github.com/godotengine/godot, 4.8-stable). It is a zip of 1.35 GB; only the part for 64-bit Windows is fetched, once."""
import io, os, re, shutil, subprocess, sys, time, urllib.request, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
URL = "https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_export_templates.tpz"; NEED = "templates/windows_release_x86_64.exe"


class Far(io.RawIOBase):   # a file on the net, read piece by piece
    def __init__(s, url):
        s.url = url; s.at = 0; r = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": "bytes=0-0"}), timeout=60); s.size = int(r.headers["Content-Range"].split("/")[1]); s.url = r.geturl()
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.at
    def seek(s, n, how=0): s.at = n if how == 0 else s.at + n if how == 1 else s.size + n; return s.at
    def readinto(s, b):
        if s.at >= s.size or not len(b): return 0
        for k in range(4):
            try: d = urllib.request.urlopen(urllib.request.Request(s.url, headers={"Range": f"bytes={s.at}-{min(s.size, s.at + len(b)) - 1}"}), timeout=120).read(); break
            except OSError:
                if k == 3: raise
                time.sleep(2 ** k)
        b[:len(d)] = d; s.at += len(d); return len(d)


t = time.time(); kit = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(GODOT).parent / "bo-dong-goi"; exe = kit / "windows_release_x86_64.exe"
if not exe.exists():
    kit.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BufferedReader(Far(URL), 8 << 20)) as z, z.open(NEED) as a, open(str(exe) + ".part", "wb") as b: shutil.copyfileobj(a, b, 4 << 20)   # zipfile checks the sum of what it unpacks
    os.replace(str(exe) + ".part", exe); print("packing kit:", exe.stat().st_size >> 20, "MB in", round(time.time() - t), "s")
f = ROOT / "export_presets.cfg"; keep = f.read_text(encoding="utf8"); out = ROOT / "ban-choi"; out.mkdir(exist_ok=True); (out / ".gdignore").touch(); (ROOT / "anh" / ".gdignore").touch() if (ROOT / "anh").exists() else None
try:
    f.write_text(keep.replace('custom_template/release=""', f'custom_template/release="{exe.as_posix()}"'), encoding="utf8"); r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--export-release", "Windows", str(out / "Avalon.exe")], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=280)
finally: f.write_text(keep, encoding="utf8")
bad = [l for l in (r.stdout + r.stderr).splitlines() if re.search("ERROR|error:", l)]; e = out / "Avalon.exe"; print("\n".join(bad[:12])); print("packed:", e, e.stat().st_size >> 20 if e.exists() else "NOTHING", "MB, exit", r.returncode, ", all in", round(time.time() - t), "s")
