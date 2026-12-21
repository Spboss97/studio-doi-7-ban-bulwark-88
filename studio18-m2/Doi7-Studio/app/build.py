"""Build a self-contained, offline Avalon 17 game and its headless QA module."""
from pathlib import Path
import argparse, base64, hashlib, json, os, re, tempfile

B = Path(__file__).resolve().parent
if (B/'pairs/roster/roster.json').is_file():
    os.environ['DOI7_HOME']=str(B)
CORE = ('language','G03','S03','base','engine','loot','skills','pose')
UI = ('world_en','story','draw','rig','view','bag')
GAME = 'Avalon-17.html'


def read(path):
    return path.read_text(encoding='utf-8')


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<','\\u003c').replace('>','\\u003e')


def atomic(path, payload):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile('wb',dir=path.parent,delete=False) as f:
        f.write(payload.encode('utf-8'))
    os.replace(f.name, path)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def local_label(script):
    return script.replace('Bản thử đám mây','Đội 7 · Bản dựng tại máy').replace('Cloud preview','Team 7 · Local build')


def assemble(out, *, dev=False, local=False, rules_only=False):
    # Build from trusted source and the validated model interface exclusively.
    # No dynamic model imports from the job tree.
    src = B/'src'
    def js(group):
        return '\n'.join(read(src/(f+'.js')) for f in group)
    world = compact(json.loads(read(B/'THE-GIOI.json')))
    allowed = compact(json.loads(read(B/'allowed.json')))
    import staff17
    staff = staff17.parts(out, dev=dev)
    if re.search(r'</script|<!--', staff, re.I):
        raise ValueError('Mã đề xuất không an toàn để ghép vào trang.')
    engine = 'const ALLOWED='+allowed+';\nconst DEFAULT='+world+';\n'+staff+'\n'+js(CORE)
    symbols = set(re.findall(r'^(?:const|let|function|class) ([A-Za-z_$][A-Za-z_$0-9]*)', engine, re.M))
    symbols.update(['H','clamp','dist','TAU','difficultyScale','formationRole','TEAM17'])
    raw = '"use strict";\n'+engine+'\nmodule.exports={'+','.join(sorted(symbols))+'};\n'
    atomic(out/'checks/base.cjs',raw)
    if rules_only:
        return out/'checks/base.cjs'
    images = {p.stem:'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
              for p in sorted((B/'art').glob('*.png'))}
    body = engine+'\nconst PNG='+compact(images)+';\n'+js(UI)
    if local:
        body = local_label(body)
    template = read(src/'page.html')
    if len(re.findall(r'STYLE(?:15|17)|PLAY(?:15|17)', template)) != 2:
        raise ValueError('Cấu trúc trang không hợp lệ')
    styles=read(src/'style.css')+'\n'+read(src/'bag.css')
    template = re.sub(r'STYLE(?:15|17)',lambda _:styles,template)
    html = re.sub(r'PLAY(?:15|17)',lambda _:body,template)
    dest = out/GAME
    atomic(dest, html)
    if not dev:
        record = dict(gameSHA256=sha(dest), baseSHA256=sha(out/'checks/base.cjs'),
                      staffSHA256=hashlib.sha256(staff.encode()).hexdigest(), local=local)
        atomic(out/'checks/production.json', json.dumps(record,indent=2))
    return dest


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--rules',action='store_true')
    parser.add_argument('--final',action='store_true')
    args = parser.parse_args()
    final = args.final or (B/'checks/production.json').is_file()
    dest = assemble(B,dev=not final,rules_only=args.rules)
    print('Production' if final else 'Development',dest.name,dest.stat().st_size,sha(dest))

