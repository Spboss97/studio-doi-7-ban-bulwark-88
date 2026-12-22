"""Avalon 19 story mode page: the accepted staff packs, run by src19 and drawn with pixelfx.

build(out) writes out/Avalon-Cot-truyen.html from every pack in story19/packs (packs reach that folder only
through the Studio 19 acceptance gate). `python game19.py PACKS_DIR OUT.html` does the same by hand.
"""
from pathlib import Path
import base64,json,os,re,sys,tempfile
HERE=Path(__file__).resolve().parent
PACKS=HERE/'packs'
FIELDS=('map','name','boss','lead','next','stats','monsters','props','ambience','bossDesign','lead_lines','folk','legend','quests','signs')

def packs(folder=PACKS):
 out=[]
 for f in sorted(Path(folder).glob('map*.json')):
  p=json.loads(f.read_text(encoding='utf8'))
  if p.get('format')=='avalon-story-pack-19':out.append(vietnamese(sprites({k:p.get(k) for k in FIELDS}),p.get('vi')))
 return out
# Avalon-17's own painted art (app/art) and its sprite tables (app/src): frame numbers of units.png.
SPRITE_RULES=[(r'dragon',21),(r'bell|shard',23),(r'lantern|lighthouse|ferry',14),(r'rider|horse|cart',10),(r'crossbow|archer|hunter|angler|cung|cướp',3),
 (r'crow|raven|owl|quạ|ong',6),(r'wolf|hound|fox|dog|chó|chuột|rat|boar|bear',1),(r'spider|ant\b|mosquito|nhện',12),(r'bat\b|dơi',9),
 (r'frog|toad|leech|crocodile|turtle|crab|ếch',8),(r'golem|boulder|stone|worm|snowman',15),(r'snake|serpent|squid|shark|vine',16),
 (r'skeleton|bone|corpse|legion|headless|xương',7),(r'fire|ember|cinder|lava|ash|phoenix|torch|đuốc|bù nhìn',11),
 (r'druid|mage|witch|priest|monk|cultist|nun',5),(r'ghost|spirit|wraith|shade|siren|soul|mist|banner|sin',4),
 (r'sprite|tree|swan|apple|angel|mirror|crystal',18),(r'knight|soldier|armor|guard|lancer|foreman|miner|giant|traitor|keeper|standard|khiên|lính|dwarf',2)]
BOSS_SPRITE={1:20,2:13,3:16,4:15,5:17,6:14,7:10,8:18,9:21,10:22}
def sprites(row):
 for i,m in enumerate(row.get('monsters') or []):
  name=(m.get('name') or '').lower()
  m['sprite']=next((k for pat,k in SPRITE_RULES if re.search(pat,name)),1+i%12)
 row['bossSprite']=BOSS_SPRITE.get(row.get('map'),20)
 return row
def art():
 """The painted sheets and frame tables of Avalon-17, when this package has them."""
 app=HERE.parent;pics={}
 for k in ('units','boss','fields','cover'):
  f=app/'art'/(k+'.png')
  if f.is_file():pics[k]='data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
 try:
  draw=(app/'src'/'draw.js').read_text(encoding='utf8');rig=(app/'src'/'rig.js').read_text(encoding='utf8')
  frames=re.search(r'^const frames=(\[\[.*?\]\]);',draw,re.M).group(1)
  royal=re.search(r'royalFrames=(\[\[.*?\]\]);',rig).group(1)
  edges=re.search(r'^const unitEdges=(\{.*?\n\});',rig,re.M|re.S).group(1)
 except (OSError,AttributeError):return None
 if 'units' not in pics:return None
 return '{frames:'+frames+',royal:'+royal+',edges:'+edges+',png:'+json.dumps(pics)+'}'
def kenney():
 """Kenney's CC0 pixel tiles (vendor/kenney): houses, gates, walls, trees, rocks, graves for the map scenery."""
 d=HERE/'vendor'/'kenney'
 if not (d/'atlas.png').is_file():return ''
 meta=json.loads((d/'sprites.json').read_text(encoding='utf8'))
 meta['src']='data:image/png;base64,'+base64.b64encode((d/'atlas.png').read_bytes()).decode('ascii')
 return '<script>window.AVALON19_KENNEY='+script(json.dumps(meta,separators=(',',':')))+';</script>'
def objects():
 """Each chapter's objects drawn by the studio painter (art/atlas.png + art/sprites.json, from painter19.py art)."""
 d=HERE/'art'
 if not (d/'atlas.png').is_file() or not (d/'sprites.json').is_file():return ''
 meta=json.loads((d/'sprites.json').read_text(encoding='utf8'))
 meta['src']='data:image/png;base64,'+base64.b64encode((d/'atlas.png').read_bytes()).decode('ascii')
 print('art:',len(meta.get('sprites',{})),'painted objects')
 return '<script>window.AVALON19_OBJ='+script(json.dumps(meta,separators=(',',':')))+';</script>'
# drawn still: the clip changed colour or tore, or the thing should not move at all. A kind leaves this list once the animator has redone it.
STILL=re.compile(r'\d+/(standing_stones)|9/vent|3/mud_pool')
def motion():
 """The animator's moving objects (art/anim.png + art/anim.json, from animator19.py)."""
 d=HERE/'art'
 if not (d/'anim.png').is_file() or not (d/'anim.json').is_file():return ''
 meta=json.loads((d/'anim.json').read_text(encoding='utf8'))
 meta['clips']={k:v for k,v in (meta.get('clips') or {}).items() if not STILL.fullmatch(k)}
 if not meta['clips']:return ''
 meta['src']='data:image/png;base64,'+base64.b64encode((d/'anim.png').read_bytes()).decode('ascii')
 print('anim:',len(meta['clips']),'moving objects')
 return '<script>window.AVALON19_ANIM='+script(json.dumps(meta,separators=(',',':')))+';</script>'
def music():
 """Each chapter's music by the studio composer (story19/music/cNN-explore.mp3, cNN-boss.mp3, from composer19.py)."""
 d=HERE/'music';tracks={}
 if not d.is_dir():return ''
 for f in sorted(d.glob('c??-*.mp3')):
  m=re.fullmatch(r'c(\d\d)-(explore|boss)\.mp3',f.name)
  if m and 1<=int(m.group(1))<=10:tracks['%d/%s'%(int(m.group(1)),m.group(2))]='data:audio/mpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
 if not tracks:return ''
 print('music:',len(tracks),'tracks')
 return '<script>window.AVALON19_MUSIC='+script(json.dumps({'tracks':tracks},separators=(',',':')))+';</script>'
def sounds():
 """Background sounds of each place (sound/, from the team's moodist store by sound/sound19.py) and Tone.js (MIT) for effects."""
 d=HERE/'sound';out='<script>'+script((HERE/'vendor'/'tone19.js').read_text(encoding='utf8'))+'</script>'
 meta=d/'sound.json'
 if not meta.is_file():return out
 m=json.loads(meta.read_text(encoding='utf8'));amb={}
 for names in m.get('places',{}).values():
  for n in names:
   f=d/n
   if n not in amb and f.is_file():amb[n]='data:audio/mpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
 fx={};note=d/'sfx.json'   # effects made by sound/foley19.py: swing1, swing2 ... are takes of one sound
 for k,v in (json.loads(note.read_text(encoding='utf8')) if note.is_file() else {}).items():
  f=d/('sfx-%s.mp3'%k)
  if f.is_file():fx.setdefault(k.rstrip('0123456789'),[]).append([v.get('db',-12),'data:audio/mpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')])
 print('sound:',len(amb),'ambience loops,',sum(map(len,fx.values())),'effects')
 return out+'<script>window.AVALON19_SOUND='+script(json.dumps({'places':m.get('places',{}),'amb':amb,'fx':fx},separators=(',',':')))+';</script>'
def backgrounds():
 """Painted map backgrounds (story19/bg/m001.png ... m100.png, drawn by ChatGPT from chatgpt/PROMPTS-100-MAP.md),
 embedded as JPEG (the page only loads data: images). Without Pillow, bg/nen-anh.ps1 makes the JPEGs first."""
 d=HERE/'bg';best={}
 if not d.is_dir():return ''
 for f in sorted(d.iterdir()):
  m=re.fullmatch(r'm(\d{3})\.(png|jpg|jpeg|webp)',f.name.lower())
  if m and 1<=int(m.group(1))<=100:
   n=int(m.group(1))
   if n not in best or f.suffix.lower() in ('.jpg','.jpeg'):best[n]=f
 if not best:return ''
 try:
  from PIL import Image
 except ImportError:
  Image=None
 import io
 have={}
 for n,f in best.items():
  if Image:
   try:
    im=Image.open(f).convert('RGB')
   except OSError:
    print('bg: cannot read',f.name);continue
   if im.width>1280:im=im.resize((1280,round(im.height*1280/im.width)),Image.LANCZOS)
   buf=io.BytesIO();im.save(buf,'JPEG',quality=86,optimize=True);data,mime=buf.getvalue(),'jpeg'
  else:
   data=f.read_bytes();mime='jpeg' if f.suffix.lower() in ('.jpg','.jpeg') else f.suffix.lower()[1:]
   if len(data)>1500000:print('bg:',f.name,'is',len(data)//1024,'KB; run bg/nen-anh.ps1 to shrink it');continue
  have[n]='data:image/'+mime+';base64,'+base64.b64encode(data).decode('ascii')
 if not have:return ''
 print('bg:',len(have),'painted backgrounds')
 return '<script>window.AVALON19_BG='+script(json.dumps({'have':have},separators=(',',':')))+';</script>'
def layers():
 """The painted maps taken apart by layer19.py: where liquid lies (core.js) and what moves (view.js)."""
 d=HERE/'bg'/'lop';f=d/'lop.json'
 if not f.is_file():return ''
 data=json.loads(f.read_text(encoding='utf8'));pic=lambda p:'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
 for n,e in data.items():
  for key,name in (('codes','dong'),('sails','coi')):
   p=d/('m%03d-%s.png'%(int(n),name))
   if p.is_file() and (key!='sails' or 'mill' in e):e[key]=pic(p)
 print('layers:',len(data),'maps with moving parts')
 return '<script>window.AVALON19_LOP='+script(json.dumps(data,separators=(',',':')))+';</script>'
def made():
 """Maps built layer by layer (map19.py): maps/mNNN/lop.json with the layer pictures."""
 out={}
 for d in sorted((HERE/'maps').glob('m[0-9][0-9][0-9]')) if (HERE/'maps').is_dir() else []:
  f=d/'lop.json'
  if not f.is_file():continue
  e=json.loads(f.read_text(encoding='utf8'));e['pics']={}
  for p in sorted(d.iterdir()):
   if p.suffix in ('.webp','.png'):e['pics'][p.stem]='data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
  out[int(d.name[1:])]=e
 if not out:return ''
 print('made:',len(out),'maps built layer by layer')
 return '<script>window.AVALON19_MAPS='+script(json.dumps(out,separators=(',',':')))+';</script>'
def rot():
 """rot.js (BSD-3, vendor/rot) for the stage layouts; the game falls back to its mixed field without it."""
 f=HERE/'vendor'/'rot'/'rot.min.js'
 return '<script>'+script(f.read_text(encoding='utf8'))+'</script>' if f.is_file() else ''
def design():
 """Avalon-17's rig tuning (G06Rig/S06Rig) that the legacy skeleton reads as e.world.design."""
 f=HERE.parent/'THE-GIOI.json'
 if not f.is_file():return 'null'
 return json.dumps(json.loads(f.read_text(encoding='utf8')).get('design') or {},separators=(',',':'))
def team17(packs):
 """Motion crews (G06 ink, S06 pace, H10 hero, N11 monsters, B12 bosses) that the staff picked, newest chapter wins."""
 out={}
 for p in sorted(packs,key=lambda p:p.get('map',0)):
  for k,v in (p.get('crew') or {}).items():
   if isinstance(v,dict):out[k]=v
 return json.dumps(out or None,separators=(',',':'))
def legacy():
 """Avalon-17's own cutout skeleton (pose.js, draw.js, rig.js), loaded unchanged behind a small shim.
 Its crews (H10 hero, N11 monsters, B12 bosses) and rig tuning (G06Rig/S06Rig) come from the staff's picks."""
 src=HERE.parent/'src';parts=[]
 for k in ('pose','draw','rig'):
  f=src/(k+'.js')
  if not f.is_file():return ''
  t=f.read_text(encoding='utf8')
  if k=='draw':t=re.sub(r'^const art=\{\},cvs=.*$','const art=window.Legacy17Art;',t,count=1,flags=re.M)
  parts.append(t)
 shim=('const W=1152,H=620,TAU=2*Math.PI,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);'
  'const TEAM17=window.AVALON19_TEAM17||undefined;let ctx=null,opt={effects:true};')
 api='window.Legacy17={articulated,poseFrame,character,setCtx:c=>{ctx=c},ready:()=>!!(art.units&&art.boss)};'
 return '<script>window.Legacy17Art={};try{(function(){"use strict";'+script(shim+'\n'+'\n'.join(parts)+'\n'+api)+'})()}catch(e){console.warn("legacy17",e)}</script>'
def world():
 """Per-stage difficulty of Avalon-17's 100 maps (THE-GIOI.json): hp, damage, speed, seed."""
 f=HERE.parent/'THE-GIOI.json'
 if not f.is_file():return 'null'
 maps=sorted(json.loads(f.read_text(encoding='utf8'))['maps'],key=lambda m:m['id'])
 return json.dumps([{k:m[k] for k in ('hp','damage','speed','seed')} for m in maps],separators=(',',':'))
def fixed_names(n):
 """The design doc's own Vietnamese names (spec.json), for a chapter the translator has not delivered yet."""
 f=HERE/'spec.json'
 m=next((m for m in json.loads(f.read_text(encoding='utf8'))['maps'] if m.get('id')==n),None) if f.is_file() else None
 return {**{k:m[k] for k in ('name','boss','lead','next')},'monsters':[{'name':x['name']} for x in m['monsters']]} if m else None
def vietnamese(row,vi):
 """Player-facing text in Vietnamese where the translator (D13) delivered it; English stays otherwise."""
 if not isinstance(vi,dict):
  vi=fixed_names(row.get('map'))
  if not vi:return row
 # the engine reads the English originals to place terrain, monsters and landmarks
 row['en']={'name':row.get('name'),'boss':row.get('boss'),'monsters':[{'name':m.get('name'),'skill':m.get('skill')} for m in row.get('monsters') or []]}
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
 css='[hidden]{display:none!important}html,body{margin:0;height:100%;background:#0b1112;color:#ece6d6;font:15px/1.45 system-ui,sans-serif}#wrap{position:relative;max-width:177.7vh;margin:auto;aspect-ratio:16/9;max-height:100vh}canvas{width:100%;height:100%;image-rendering:pixelated;display:block;background:#000}.box{position:absolute;background:rgba(10,16,18,.86);border:1px solid #6d5a3a;border-radius:6px;padding:8px 12px}#top{left:8px;top:8px;right:8px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}#bar{width:160px;height:10px;background:#3a1010;border-radius:3px;overflow:hidden}#hp,#bosshp{height:100%;background:#d44;width:100%}#quest{color:#f3d58a}#status{color:#f08a6a}#hint{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(0,0,0,.6);padding:4px 10px;border-radius:4px;min-height:1em}#hint:empty{display:none}#boss{left:20%;right:20%;top:56px;text-align:center}#boss>div{height:8px;background:#3a1010;margin-top:4px}#dlg{left:8%;right:8%;bottom:44px}#dlgname{color:#f3d58a;font-weight:600}#dlgopts{color:#9fb7ad;font-size:13px;margin-top:4px}#legend,#menu{inset:6% 10%;overflow:auto}#legend h2,#menu h1{font-family:"Times New Roman",Cambria,serif;color:#f3d58a;margin:.2em 0 .6em}#legtext{font:18px/1.7 "Times New Roman",Cambria,serif}#keys{margin:0 0 10px;color:#cfe0d8}#again{font:inherit;font-size:13px;padding:6px 10px;background:#3a2420;color:inherit;border:1px solid #6d5a3a;border-radius:4px;cursor:pointer}.chapter{margin:4px 0 8px}.chapter>div:first-child{color:#f3d58a;margin-bottom:4px}.beats{display:grid;grid-template-columns:repeat(10,1fr);gap:4px}#maps{display:grid;gap:8px}#maps button{font:inherit;font-size:13px;padding:6px 4px;background:#20302c;color:inherit;border:1px solid #6d5a3a;border-radius:4px;cursor:pointer;text-align:left}#maps button:disabled{opacity:.45;cursor:default}small{color:#9fb7ad}'
 body=('<div id="wrap"><canvas id="view"></canvas>'
  '<div id="top" class="box" hidden><b id="place"></b><div id="bar"><div id="hp"></div></div><span id="stats"></span><span id="quest"></span><span id="status"></span></div>'
  '<div id="boss" class="box" hidden><span id="bossname"></span><div><div id="bosshp"></div></div></div>'
  '<div id="hint"></div>'
  '<div id="dlg" class="box" hidden><div id="dlgname"></div><div id="dlgtext"></div><div id="dlgopts"></div></div>'
  '<div id="legend" class="box" hidden><h2 id="legtitle"></h2><p id="legtext"></p><p id="legnext"></p></div>'
  '<div id="menu" class="box"><h1>Mười hồi chuông Avalon · Cốt truyện</h1><p id="keys"><small>WASD/mũi tên: đi · J/Space: chém (giữ để chém liên tục) · K/Shift: lướt · Q: uống bình máu · E: nói chuyện, dùng rương, chợ, thợ rèn · P: tạm dừng · M: tắt/bật âm thanh · Esc: về bản đồ. Game tự lưu.</small></p><div id="maps"></div>'
  '<p><button id="again" type="button">Chơi lại từ đầu</button></p><p><small>'
  'Lời thoại, truyền thuyết, nhiệm vụ, kỹ năng quái, cảnh quan và thiết kế trùm do đội 19 hồ sơ của Đội 7 Studio làm và qua nghiệm thu. '
  'Hiệu ứng: pixelfx (MIT, Patch; Hugo Duprez/Sprite Fusion; Hollow Crown). Nền và vật thể: họa sĩ của đội (ComfyUI, Z-Image-Turbo, Apache-2.0). Hoạt ảnh: Wan 2.2 (Apache-2.0). Nhạc: nhạc sĩ của đội (ACE-Step 1.5, Apache-2.0). Âm nền: Moodist (Pixabay/CC0). Tiếng động: Stable Audio 3 (Stability AI Community License) và Tone.js (MIT). Tranh ô: Kenney (kenney.nl, CC0). Bố cục: rot.js (BSD-3).</small></p></div></div>')
 csp="default-src 'none';script-src 'unsafe-inline';style-src 'unsafe-inline';img-src data: blob:;media-src data: blob:;worker-src blob:"
 return ('<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  f'<meta http-equiv="Content-Security-Policy" content="{csp}"><title>Avalon · Cốt truyện</title><style>{css}</style>{body}'
  '<script>'+script((HERE/'vendor'/'pixelfx19.js').read_text(encoding='utf8'))+'</script>'
  '<script>window.AVALON19_PACKS='+script(data)+';window.AVALON_ART='+script(art() or 'null')+';window.AVALON19_WORLD='+script(world())+';window.AVALON19_DESIGN='+script(design())+';window.AVALON19_TEAM17='+script(team17(rows))+';</script>'+legacy()+
  kenney()+objects()+motion()+music()+sounds()+backgrounds()+layers()+made()+rot()+
  '<script>'+script((src/'room.js').read_text(encoding='utf8'))+'</script>'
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
