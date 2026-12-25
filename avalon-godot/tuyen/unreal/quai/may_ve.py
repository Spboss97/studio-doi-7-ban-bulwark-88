"""ComfyUI on a port of its own, for one job and then off again.  with Comfy() as c: c.run(graph)   n("NodeType", input=...) makes a node."""
import json, subprocess, time, urllib.error, urllib.request as U
from pathlib import Path
ROOT = Path(r"E:\ComfyUI\ComfyUI_windows_portable"); IN, OUT = ROOT / "ComfyUI" / "input", ROOT / "ComfyUI" / "output"
n = lambda t, **k: dict(class_type=t, inputs=k)
class Comfy:
    def __init__(s, log, port=8190): s.url = "http://127.0.0.1:%d" % port; s.port = port; s.log = open(log, "w", encoding="utf8")
    def get(s, u): return json.load(U.urlopen(s.url + u, timeout=30))
    def __enter__(s):
        s.p = subprocess.Popen([str(ROOT / "python_embeded" / "python.exe"), "-s", str(ROOT / "ComfyUI" / "main.py"), "--port", str(s.port), "--disable-auto-launch", "--reserve-vram", "5.5"]      # others draw on this card too: an Unreal open beside it once stopped when all of it was taken
           , cwd=ROOT, stdout=s.log, stderr=s.log)
        for _ in range(120):
            try: s.get("/system_stats"); break
            except Exception: time.sleep(1)
        s.info = s.get("/object_info"); return s
    def __exit__(s, *_): s.p.terminate(); s.p.wait(30); s.log.close()
    def run(s, P, most=540):
        t0 = time.time()
        for k, q in P.items():      # the names of inputs differ between versions: said before anything is computed
            d = s.info[q["class_type"]]["input"]; a = {**d.get("required", {}), **d.get("optional", {})}; miss = [x for x in d.get("required", {}) if x not in q["inputs"]]; odd = [x for x in q["inputs"] if x.split(".")[0] not in a]
            if miss or odd: print("INPUT", k, q["class_type"], "missing", {x: a[x] for x in miss}, "unknown", odd)
        try: pid = json.load(U.urlopen(U.Request(s.url + "/prompt", json.dumps({"prompt": P}).encode(), {"Content-Type": "application/json"})))["prompt_id"]
        except urllib.error.HTTPError as e: print(e.read().decode()[:3000]); return None
        while time.time() - t0 < most:
            h = s.get("/history/" + pid)
            if pid in h:
                print("%.0fs" % (time.time() - t0), h[pid]["status"]["status_str"]); [print(m[1].get("node_type"), str(m[1].get("exception_message"))[:600]) for m in h[pid]["status"]["messages"] if m[0] == "execution_error"]; return h[pid]["outputs"]
            time.sleep(1)
        print("not ready after", most, "s"); return None
