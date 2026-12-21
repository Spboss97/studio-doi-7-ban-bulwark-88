"""Avalon 19 story mode page: the accepted staff packs, run by src19 and drawn with pixelfx.

build(out) writes out/Avalon-Cot-truyen.html from every pack in story19/packs (packs reach that folder only
through the Studio 19 acceptance gate). `python game19.py PACKS_DIR OUT.html` does the same by hand.
"""
from pathlib import Path
import json,os,sys,tempfile
HERE=Path(__file__).resolve().parent
PACKS=HERE/'packs'
FIELDS=('map','name','boss','lead','next','stats','monsters','props','ambience','bossDesign','lead_lines','folk','legend','quests','signs')

def packs(folder=PACKS):
 out=[]
 for f in sorted(Path(folder).glob('map*.json')):
  p=json.loads(f.read_text(encoding='utf8'))
  if p.get('format')=='avalon-story-pack-19':out.append(vietnamese({k:p.get(k) for k in FIELDS},p.get('vi')))
 return out
def vietnamese(row,vi):
 """Player-facing text in Vietnamese where the translator (D13) delivered it; English stays otherwise."""
 if not isinstance(vi,dict):return row
 for k in ('name','boss','lead','next','lead_lines','folk','legend','quests'):
  v=vi.get(k)
  if isinstance(v,dict) and isinstance(row.get(k),list):v=[v[x] for x in sorted(v)]
  if v:row[k]=v
 for m,v in zip(row.get('monsters') or [],vi.get('monsters') or []):
  for k in ('name','skill'):
   if isinstance(v,dict) and v.get(k):m[k]=v[k]
 return row
def script(text):return text.replace('</','<\\/')
def page(rows):
 src=HERE/'src19'
 data=json.dumps(rows,ensure_ascii=False,separators=(',',':'))
 css='html,body{margin:0;height:100%;background:#0b1112;color:#ece6d6;font:15px/1.45 system-ui,sans-serif}#wrap{position:relative;max-width:1280px;margin:auto;aspect-ratio:16/9;max-height:100vh}canvas{width:100%;height:100%;image-rendering:pixelated;display:block;background:#000}.box{position:absolute;background:rgba(10,16,18,.86);border:1px solid #6d5a3a;border-radius:6px;padding:8px 12px}#top{left:8px;top:8px;right:8px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}#bar{width:160px;height:10px;background:#3a1010;border-radius:3px;overflow:hidden}#hp,#bosshp{height:100%;background:#d44;width:100%}#quest{color:#f3d58a}#status{color:#f08a6a}#hint{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(0,0,0,.6);padding:4px 10px;border-radius:4px;min-height:1em}#hint:empty{display:none}#boss{left:20%;right:20%;top:56px;text-align:center}#boss>div{height:8px;background:#3a1010;margin-top:4px}#dlg{left:8%;right:8%;bottom:44px}#dlgname{color:#f3d58a;font-weight:600}#dlgopts{color:#9fb7ad;font-size:13px;margin-top:4px}#legend,#menu{inset:6% 10%;overflow:auto}#legend h2,#menu h1{font-family:Georgia,serif;color:#f3d58a;margin:.2em 0 .6em}#legtext{font:18px/1.7 Georgia,serif}#maps{display:grid;gap:8px}#maps button{font:inherit;padding:10px;background:#20302c;color:inherit;border:1px solid #6d5a3a;border-radius:4px;cursor:pointer;text-align:left}#maps button:disabled{opacity:.45;cursor:default}small{color:#9fb7ad}'
 body=('<div id="wrap"><canvas id="view"></canvas>'
  '<div id="top" class="box"><b id="place"></b><div id="bar"><div id="hp"></div></div><span id="stats"></span><span id="quest"></span><span id="status"></span></div>'
  '<div id="boss" class="box" hidden><span id="bossname"></span><div><div id="bosshp"></div></div></div>'
  '<div id="hint"></div>'
  '<div id="dlg" class="box" hidden><div id="dlgname"></div><div id="dlgtext"></div><div id="dlgopts"></div></div>'
  '<div id="legend" class="box" hidden><h2 id="legtitle"></h2><p id="legtext"></p><p id="legnext"></p></div>'
  '<div id="menu" class="box"><h1>Mười hồi chuông Avalon · Cốt truyện</h1><div id="maps"></div>'
  '<p><small>WASD/mũi tên: đi · J/Space: chém · K/Shift: lướt · Q: uống bình máu · E: nói chuyện, dùng rương, chợ, thợ rèn.<br>'
  'Lời thoại, truyền thuyết, nhiệm vụ, kỹ năng quái, cảnh quan và thiết kế trùm do đội 19 hồ sơ của Đội 7 Studio làm và qua nghiệm thu. '
  'Hiệu ứng: pixelfx (MIT, Patch; Hugo Duprez/Sprite Fusion; Hollow Crown).</small></p></div></div>')
 csp="default-src 'none';script-src 'unsafe-inline';style-src 'unsafe-inline';img-src data: blob:"
 return ('<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  f'<meta http-equiv="Content-Security-Policy" content="{csp}"><title>Avalon · Cốt truyện</title><style>{css}</style>{body}'
  '<script>'+script((HERE/'vendor'/'pixelfx19.js').read_text(encoding='utf8'))+'</script>'
  '<script>window.AVALON19_PACKS='+script(data)+';</script>'
  '<script>'+script((src/'core.js').read_text(encoding='utf8'))+'</script>'
  '<script>'+script((src/'view.js').read_text(encoding='utf8'))+'</script></html>')
def write(path,rows):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as f:f.write(page(rows))
 os.replace(f.name,path);return path
def build(out):
 return write(Path(out)/'Avalon-Cot-truyen.html',packs())
if __name__=='__main__':
 print(write(sys.argv[2],packs(sys.argv[1])))
