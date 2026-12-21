"""Studio 19 outputs: the staff report and (when present) the story game."""
from pathlib import Path
from html import escape
import json,os,tempfile
B=Path(__file__).resolve().parent
NAMES={'D13':'Dịch game','G01':'Trạng thái quái 1-5','S01':'Trạng thái quái 6-10','G02':'Cơ chế quái 1-5','S02':'Cơ chế quái 6-10',
 'G03':'Hàm máu quái','S03':'Hàm máu trùm','G04':'Lời thoại NPC dẫn chuyện','S04':'Lời thoại dân thường',
 'G05':'Truyền thuyết sau trùm','S05':'Nhật ký nhiệm vụ','G06':'Đạo cụ cảnh quan','S06':'Thời tiết và sinh vật nền',
 'G07':'QA quái và chỉ số','S07':'QA cảnh, trùm và lời văn','H10':'Biển hiệu rương, chợ, thợ rèn','N11':'Hiệu ứng kỹ năng quái',
 'B12':'Thiết kế trùm','T08':'Trưởng nhóm: giao lại lỗi','M09':'Giám sát: chọn cách sửa'}
def atomic(path,text):
 path.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as f:f.write(text)
 os.replace(f.name,path)
def report(out):
 log=json.loads((out/'checks/story19-work.json').read_text(encoding='utf8'))
 gate=json.loads((out/'checks/Nghiem-thu-cot-truyen.json').read_text(encoding='utf8'))
 rows=[]
 for r in log:
  body=''
  for h in r['history']:
   ans=json.dumps(h['answer'],ensure_ascii=False,indent=1) if h['answer'] is not None else '—'
   verdict='Đạt' if not h['problems'] else 'Chưa đạt: '+'; '.join(h['problems'])
   body+='<section><b>'+escape(h['step'])+'</b> · '+escape(h['model'])+'<pre>'+escape(ans)+'</pre><p>'+escape(verdict)+'</p></section>'
  lessons=B/'story19/lessons'/(r['profile']+'.json')
  if lessons.exists():
   notes=json.loads(lessons.read_text(encoding='utf8'))
   body+='<p><i>Bài học đã lưu cho '+escape(r['profile'])+':</i></p><ul>'+''.join('<li>'+escape(x['text'])+'</li>' for x in notes[-4:])+'</ul>'
  state='Đạt' if r['passed'] else 'Chưa đạt'
  if r['passed'] and r['steps'][-1].startswith('assist'):state='Đạt nhờ trợ lý giúp'
  elif r['passed'] and len(r['steps'])>1:state='Đạt sau '+str(len(r['steps'])-1)+' lần thi lại'
  rows.append('<details><summary><strong>'+escape(r['profile'])+'</strong> '+escape(NAMES.get(r['profile'],r['job']))+' <small>'+escape(state)+'</small></summary>'+body+'</details>')
 title='Avalon · Cốt truyện map '+str(gate['map'])
 head='<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><title>'+title+'</title><style>html{background:#102021;color:#ebeee5;font:16px/1.6 system-ui}body{max-width:840px;margin:auto;padding:5vw}h1{font:clamp(24px,5vw,42px) Georgia;margin:10px 0}details{border-top:1px solid #46605c;padding:10px 0}summary{cursor:pointer}strong{display:inline-block;width:3.3em;color:#f0c888}small{float:right;color:#b7ccc5}pre{background:#081414;color:#e8d9b5;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere}</style>'
 verdict='Đạt nghiệm thu' if gate['release']=='allow' else 'Còn việc phải làm lại'
 intro='<p>'+str(gate['profiles'])+'/'+str(gate.get('expected_profiles',19))+' hồ sơ đã làm việc, '+str(gate['traces'])+' phản hồi có bằng chứng. Có trợ lý giúp: '+escape(', '.join(gate['assisted']) or 'không')+'.</p>'
 if gate['problems']:intro+='<ul>'+''.join('<li>'+escape(p)+'</li>' for p in gate['problems'])+'</ul>'
 atomic(out/'Doi-ngu-19.html',head+'<h1>'+escape(title)+' · '+verdict+'</h1>'+intro+''.join(rows)+'</html>')
 return out/'Doi-ngu-19.html'
def assemble(out):
 out=Path(out);report(out)
 game=B/'story19'/'game19.py'
 if game.exists():
  import importlib.util
  spec=importlib.util.spec_from_file_location('game19',game);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  return mod.build(out)
 return None
