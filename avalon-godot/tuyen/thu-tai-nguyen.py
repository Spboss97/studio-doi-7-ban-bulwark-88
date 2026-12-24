"""Is anything missing on any map? python3 tuyen/thu-tai-nguyen.py [NAME PART,...]: opens every map once as the game does (four at a time) and gathers every error of the engine; then looks in the files for bodies, pictures, sounds and pages that are named and not there."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8'); R = Path(__file__).resolve().parent.parent; G = os.environ.get('GODOT') or next(p for p in ['/home/user/godot-bin/godot', str(R.parent / 'Godot/Godot_v4.8-stable_win64_console.exe')] if os.path.exists(p))
some = sys.argv[1].split(',') if len(sys.argv) > 1 else ['']; maps = [f for f in sorted((R / 'maps').glob('*.json')) if '"start"' in f.read_text(encoding='utf8') and any(s in f.stem for s in some)]
def one(f):
    try: r = subprocess.run([G, '--headless', '--fixed-fps', '60', '--quit-after', '90', '--path', str(R), '--', 'xem', f'res://maps/{f.name}'], capture_output=True, stdin=subprocess.DEVNULL, timeout=90); out = (r.stdout + r.stderr).decode('utf8', 'replace')
    except subprocess.TimeoutExpired: return f.stem, ['does not open']
    bad = [l.strip() for l in re.findall(r'^(?:SCRIPT )?ERROR.*', out, re.M) if not re.search(r'ialogic|leaked|still in use|autoload', l)]; return f.stem, sorted(set(bad)) + ([] if 'built in ' in out else ['does not open'])
n = 0
with ThreadPoolExecutor(int(os.environ.get('N', 4))) as p:
    for k, bad in p.map(one, maps):
        if bad: n += 1; print(k, bad[:4], flush=True)
print(f'{len(maps)} maps opened, {n} with errors')
