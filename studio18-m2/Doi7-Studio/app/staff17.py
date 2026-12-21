"""Avalon staff dispatcher. Only validated domain answers can reach the engine."""
from pathlib import Path
import json,os,sys,shutil,subprocess,time
import actors as a
from backend import trace_ready, request_config
from team11.doi7_guard import atomic_write_json
ROOT=Path(__file__).resolve().parent
D={
'G01':('Tune a hero in a large scrolling battleground with 132 monsters. Set base running speed in pixels/sec, enemy aggro radius, simultaneous engagement cap and healing percent per kill. Beginner friendly yet challenging.',dict(baseSpeed='306 325 350',aggro='295 325 355',cap='8 10 12',heal='1 2 3')),
'S01':('Balance the positions and pace of 11 platoons of 12. Choose spawn formation, pace and extra HP percent (100 is normal) on hard.',dict(spawn='ring stagger arc',pace='steady swift surge',hardHP='110 120 130')),
'G02':('Select tactical combat skills, a flanking wolf, ranged archer and heavy knight should each put different pressure on a player.',dict(wolf='bite pounce',archer='fan double',knight='charge cleave')),
'S02':('Add distinct roles for a web-spitting spider, mage and a returning foe. Favor variety and counterplay across a large arena.',dict(web='poison slow',mage='curse mend',born='flank shield')),
'G04':('Write the opening scene beats of a medieval Arthurian rescue quest. Pick the guide and where their first sign appears.',dict(guide='Elen Cai Merlin',place='oak lake tower')),
'S04':('Write a dark legend about a kingdom losing the memory of names. Choose its heralding omen and root cause.',dict(omen='bell flame shadow',cause='vow betrayal spell')),
'G05':('Choose the faction and motto motif of a medieval bestiary of 132 enemies. Make it evocative for Cai rescuing his sister.',dict(faction='guard oath hunter',slogan='night kingdom memory')),
'S05':('Choose names evoking rising danger and growing obligation for three difficulty modes in Avalon.',dict(rookie='haven light',veteran='pilgrim warden',master='abyss crown')),
'G06':('Set the visual vocabulary of 11 groups of enemy variants in an overhead action RPG. Emphasize clear motion and visible threat.',dict(trail='cinder frost spirit',mark='chevron diamond star',banner='cloth feather spike')),
'S06':('Set animation controls for a segmented walking and attacking creature. Choose stride length in px, flap amplitude in degrees and attack preparation lean in degrees.',dict(stride='30 35 40',flap='18 22 26',windup='12 15 18')),
'H10':('Design Cai, a spear wielder. Pick scarf hue, resting stance and follow-through for his spear strike. Make his silhouette and active hand readable in a crowd.',dict(scarf='amber crimson ivory',stance='guard fencer forward',follow='long snap')),
'N11':('Create the creature silhouette and movement vocabulary for 12 families. Pick a gait that reads on small sprites, color for a magical glow and casting arm motion.',dict(gait='prowl spring stomp',glow='emerald cyan ruby',cast='sweep lift')),
'B12':('Design ten legendary bosses as imposing guardians. Choose ornamental silhouette, body poise in combat, and recovery at the end of their ultimate to signal a counterattack window.',dict(regalia='sun rune thorns',poise='tower lean lunge',finish='recoil bow'))}
C={'G03':'Write function difficultyScale(mode) in JavaScript. For integer mode 0 return 65, mode 1 return 100, mode 2 return 135. Use return, if or ternary only. No arrays or declarations.',
'S03':'Write function formationRole(index) in JavaScript. Given integer monster index 0 through 131, return zero-based platoon number, 12 consecutive monsters per platoon. Use a single return with Math.floor.'}
def get(p):return json.loads(Path(p).read_text(encoding='utf8'))
def put(p,val):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 text=val if isinstance(val,str) else json.dumps(val,ensure_ascii=False,indent=2)
 t=p.with_suffix(p.suffix+'.part');t.write_bytes(text.encode());t.replace(p)
def schema(id):return {k:v.split() for k,v in D[id][1].items()}
def prepare(out):
 out=Path(out);a.BASE=out
 for n in ['run','checks','traces']:(out/n).mkdir(exist_ok=True,parents=True)
 return out
def draft(out):
 out=prepare(out)
 for id,order in C.items():
  raw=a.send(id,'brief',order,100,system='One JavaScript function only. No explanation, no Markdown, no comments or imports.')
  put(out/'checks'/(id+'-draft.js'),a.code(raw))
 for id,(order,_) in list(D.items())[:10]:
  fields=schema(id)
  raw=a.send(id,'brief',order,85,a.obj(**fields),system='Expert RPG production team. Select one value per field. JSON only.')
  put(out/'run'/(id+'.json'),validate(id,json.loads(raw)))
def validate(id,data):
 fields=schema(id)
 if not isinstance(data,dict) or set(data)!=set(fields) or any(v not in fields[k] for k,v in data.items()):raise ValueError('Sai thông số '+id)
 return data
def parts(out,dev=False):
 out=Path(out)
 if dev:
  d={id:{k:v[0] for k,v in schema(id).items()} for id in D}
  code=(ROOT/'src/dev.js').read_text('utf8')
 else:d,code=checked(out)
 return 'const TEAM17='+json.dumps(d,separators=(',',':'))+';\n'+code+'\n'

def record(out,id,key='brief'):
 hits=list((out/'traces').glob(id.lower()+'-*-'+key+'.json'))
 if len(hits)!=1:raise ValueError('Thiếu biên nhận '+id)
 z=get(hits[0]);role=z.get('role','')
 if not role.startswith(id.lower()+'-') or hits[0].name!=role+'-'+key+'.json' or not trace_ready(hits[0],role,key):raise ValueError(id+' chưa có bằng chứng hợp lệ cho '+key)
 return z
def inspect(id,js):
 node=Path(os.environ.get('DOI7_NODE') or shutil.which('node')).absolute()
 command=[str(node),'--permission','--allow-fs-read='+str(ROOT),'--disable-proto=throw','--max-old-space-size=96',str(ROOT/'inspector17.cjs')]
 result=subprocess.run(command,cwd=ROOT,input=json.dumps(dict(id=id,js=js)).encode(),timeout=15,capture_output=True,check=True)
 return json.loads(result.stdout)
def trainer(out):
 out=prepare(out);lessons=[]
 for id in C:
  key='brief'
  for attempt in range(3):
   raw=record(out,id,key)['answer'];js=a.code(raw)
   finding=inspect(id,js)
   lessons.append(dict(actor=id,attempt=attempt,trace=key,**finding))
   put(out/'checks/training.json',lessons)
   if not finding['failed']:
    put(out/'run'/(id+'.js'),js)
    break
   if attempt==2:raise ValueError('Cần sửa mã '+id+', xem checks/training.json')
   key='correct'+str(attempt+1)
   order=C[id]+' Correct the previous submission. Failing inputs and expected answers: '+json.dumps(finding,ensure_ascii=True)+'. Check edge cases at every boundary.'
   a.send(id,key,order,125,system='Repair your original JavaScript. Only one pure numeric function, no comments.')
 return lessons
def specialist(out,id,model,key,system,order,fields,limit=65):
 # Records are append-only for each task. A changed task requires a new run.
 name=id.lower()+'-'+model+'-'+key+'.json'
 cfg=request_config(id.lower()+'-'+model,order,limit,.05,8200+int(id[1:]),system,a.obj(**fields))
 if not trace_ready(out/'traces'/name,id.lower()+'-'+model,key,cfg,quarantine_bad=True):
  with a.reserve(out/'run'/'compute.lock'):
   files=a.paths(model)
   print('start',id,model,key,time.strftime('%T'),flush=True)
   with a.Worker(id,model,files,out/'traces') as worker:
    worker.ask(key,order,limit=limit,temp=.05,seed=8200+int(id[1:]),system=system,schema=a.obj(**fields))
 z=record(out,id,key)
 if z['request']['messages']!=[dict(role='system',content=system),dict(role='user',content=order)]:raise ValueError('Phân công cũ '+id)
 data=json.loads(z['answer'])
 if set(data)!=set(fields) or any(v not in fields[k] for k,v in data.items()):raise ValueError('Trả lời ngoài mẫu '+id)
 put(out/'run'/(id+'.json'),data)
 return data
def designers(out):
 out=prepare(out);system=get(ROOT/'external'/'roles.json')
 for id in ['H10','N11','B12']:
  specialist(out,id,'av','brief',system[id],D[id][0],schema(id),80)
def checked(out):
 d={};code=[]
 for id in D:
  z=record(out,id)
  if z['request']['messages'][-1]['content']!=D[id][0]:raise ValueError('Nhiệm vụ khác '+id)
  d[id]=validate(id,json.loads(z['answer']))
  if get(out/'run'/(id+'.json'))!=d[id]:raise ValueError('Kết quả thay đổi '+id)
 lessons=get(out/'checks'/'training.json')
 for id in C:
  last=[x for x in lessons if x['actor']==id][-1]
  js=a.code(record(out,id,last['trace'])['answer'])
  if (out/'run'/(id+'.js')).read_text(encoding='utf8')!=js:raise ValueError('Khác bản gốc '+id)
  test=inspect(id,js)
  if test['failed'] or test['tested']!=dict(G03=6,S03=264)[id]:raise ValueError('Chưa đạt kiểm thử '+id)
  code.append(js)
 for id in ['H10','N11','B12']:
  d[id]['keys']=motionValues(out,id)
  if d[id]['keys']!=get(out/'run'/(id+'-keys.json')):raise ValueError('Sai tư thế '+id)
 return d,'\n'.join(code)
def roster(out):
 ids=set()
 for p in (out/'traces').glob('*.json'):
  try:
   z=get(p);role=z['role'];key=z['key']
   if p.name==role+'-'+key+'.json' and trace_ready(p,role,key):ids.add(role.split('-')[0].upper())
  except (ValueError,KeyError,TypeError,OSError,AttributeError):continue
 ids=sorted(ids)
 return [id for id in ids if id not in ('T08','M09') or qualified(out,id)]
def work(out):
 out=prepare(out);draft(out);lessons=trainer(out);designers(out);choreography(out);replacements(out)
 checked(out)
 actors=sorted([*D,*C,'T08','M09'])
 if not set(actors)<=set(roster(out)):raise ValueError('Chưa đủ nhân sự đã qua bài thi. Kiểm tra T08 và M09 trong checks/lead-training.json.')
 result=dict(profiles=actors,rules={row['actor']:{k:row[k] for k in ('tested','failed')} for row in lessons})
 put(out/'checks'/'work17.json',result)
 return result
def audit(out,summary):
 out=prepare(out);v={}
 tested={'maps':summary['mapLayouts']==100,'uniqueSpawns':summary['boundarySlots']==13200,'bosses':summary['bosses']==10,'casting':summary['castTrials']>=50 and len(set(summary['spells']))>=20,'difficulties':set(r['difficulty'] for r in summary['runs'] if r['completed']>=1)>={'easy','normal','hard'}}
 tested.update(sequences=summary['roster']['skillSequences']==132,combos=summary['comboTrials']==30,movement=summary['moved']==13200)
 put(out/'checks'/'review-input.json',tested)
 for id,fields in [('G07',['maps','uniqueSpawns','difficulties','movement']),('S07',['bosses','casting','sequences','combos'])]:
  flags={k:tested[k] for k in fields}
  question='Results for your domain: '+json.dumps(flags)+'. If every boolean above is true, verdict pass. If any is false, verdict fail.'
  answer=json.loads(a.send(id,'accept',question,32,a.obj(verdict=['pass','fail']),system='Verify measured game test results. JSON only.'))
  v[id]=dict(vote=answer['verdict'],expected='pass' if all(flags.values()) else 'fail')
 profiles=roster(out)
 result=dict(profiles=profiles,votes=v,agrees=signoff(out,summary) and all(r['vote']==r['expected'] for r in v.values()) and all(tested.values()) and len(profiles)==19)
 put(out/'checks'/'qa-votes.json',result)
 if len(profiles)==19 and (out/'checks'/'work17.json').is_file():personnel(out,summary,result)
 return result
# Four independent key poses for each new specialist. Each joint is bounded
# by the rig designer's range. The staff choose the signed offsets.
def jointFields(id):
 limits=[6,12,5]
 fields={}
 for stage in range(4):
  for i,part in enumerate('bah'):
   motion=1 if stage==2 else -1 if stage<2 else 1
   if i==2:motion*=-1
   if id=='B12' and i==1:motion*=-1
   hi=limits[i] if stage in (1,2) else max(2,limits[i]//2)
   fields[part+str(stage)]=[str(motion*n) for n in range(1,hi+1)]
 return fields
def keyjob(id):
 system=get(ROOT/'external'/'roles.json')[id]
 task='Author four animation key poses for '+{'H10':'Cai thrusting a spear','N11':'a lunging monster','B12':'a boss casting an ultimate'}[id]+'. Per pose choose degrees b torso, a shoulder, h head. 0 slight anticipation, 1 full wind-up, 2 strong contact, 3 soft recovery. Make a smooth natural arc.'
 return system,task
def draftPoses(out,id):
 z=record(out,id,'poses');system,task=keyjob(id)
 if z['request']['messages']!=[dict(role='system',content=system),dict(role='user',content=task)]:raise ValueError('Cần chấm lại '+id)
 r=json.loads(z['answer']);fields=jointFields(id)
 if set(fields)!=set(r) or any(r[k] not in v for k,v in fields.items()):raise ValueError('Biên độ sai '+id)
 return [[int(r[k+str(i)]) for k in 'bah'] for i in range(4)]
def choreography(out):
 out=prepare(out)
 for id in ['H10','N11','B12']:
  system,task=keyjob(id)
  f=out/'traces'/(id.lower()+'-screenwriter-poses.json')
  cfg=request_config(id.lower()+'-screenwriter',task,145,.15,9122+int(id[1:]),system,a.obj(**jointFields(id)))
  if not trace_ready(f,id.lower()+'-screenwriter','poses',cfg,quarantine_bad=True):
   with a.reserve(out/'run'/'compute.lock'):
    print('motion',id,time.strftime('%T'),flush=True)
    with a.Worker(id,'screenwriter',a.paths('screenwriter'),out/'traces') as worker:
     worker.ask('poses',task,limit=145,temp=.15,seed=9122+int(id[1:]),system=system,schema=a.obj(**jointFields(id)))
  rehearse(out,id)


def jointReview(frames):
 errors=[]
 if len(set(tuple(row) for row in frames))!=4:errors.append('duplicate poses')
 for part,col in zip(['body','shoulder','head'],zip(*frames)):
  if abs(col[1])<=abs(col[0]) or abs(col[2])<=abs(col[3]):
   errors.append(part+' needs stronger wind-up and contact')
 return errors

def coaching(id,frames):
 # Ask for each joint's four own angles. Keep preparation/recovery
 # below the two principal beats, retaining the rig's sign convention.
 system,task=keyjob(id)
 fields={}
 from itertools import product
 for part,name in zip('bah',['torso','shoulder','head']):
  radii=jointFields(id)
  choices=[]
  for i in range(4):
   col=radii[part+str(i)]
   choices.append([col[0],col[-1]] if i in (0,3) else [col[len(col)//2],col[-1]])
  fields[name]=[' '.join(row) for row in product(*choices)]
 task+=' Review: '+', '.join(jointReview(frames))+'. Previous poses '+json.dumps(frames)+'. Correct this. For each joint return one space-delimited curve of four signed angles in order from preparation to recovery. Give the main beats more weight. JSON only.'
 return system,task,fields

def motionValues(out,id):
 draft=draftPoses(out,id)
 if not jointReview(draft):return draft
 system,task,fields=coaching(id,draft)
 z=record(out,id,'rehearsal')
 if z['request']['messages']!=[dict(role='system',content=system),dict(role='user',content=task)]:raise ValueError('Sai đề sửa động tác '+id)
 r=json.loads(z['answer'])
 if set(fields)!=set(r) or any(r[k] not in v for k,v in fields.items()):raise ValueError('Sai khớp '+id)
 corrected=[list(row) for row in zip(*[[int(x) for x in r[k].split()] for k in fields])]
 if jointReview(corrected):raise ValueError('Cần sửa động tác '+id)
 return corrected

def rehearse(out,id):
 before=draftPoses(out,id)
 defects=jointReview(before)
 if defects:
  system,task,fields=coaching(id,before)
  cfg=request_config(id.lower()+'-av',task,95,.18,1670+int(id[1:]),system,a.obj(**fields))
  if not trace_ready(out/'traces'/(id.lower()+'-av-rehearsal.json'),id.lower()+'-av','rehearsal',cfg,quarantine_bad=True):
   with a.reserve(out/'run'/'compute.lock'):
    print('rehearse',id,time.strftime('%T'),flush=True)
    with a.Worker(id,'av',a.paths('av'),out/'traces') as worker:
     worker.ask('rehearsal',task,limit=95,temp=.18,seed=1670+int(id[1:]),system=system,schema=a.obj(**fields))
 frames=motionValues(out,id)
 put(out/'run'/(id+'-keys.json'),frames)
 put(out/'checks'/(id+'-poses.json'),dict(id=id,initial=before,issues=defects,revised=frames,remaining=jointReview(frames)))


def personnel(out,summary,review):
 from html import escape
 names={
  'G01':'Tốc độ và giới hạn giao chiến','S01':'Đội hình và nhịp giao chiến',
  'G02':'Chiêu của sói, cung thủ và kỵ sĩ','S02':'Nhện, pháp sư và tái sinh',
  'G03':'Lập trình hệ số độ khó','S03':'Lập trình phân đội',
  'G04':'Khởi đầu hành trình','S04':'Điềm báo và căn nguyên',
  'G05':'Phe phái và lời thề','S05':'Danh xưng các mức khó',
  'G06':'Dấu hiệu nhận biết quái','S06':'Bước chân, cánh và lấy đà',
  'H10':'Nhân vật và thế thương','N11':'Hình thể và dáng đi của quái','B12':'Tạo hình và tuyệt chiêu trùm',
  'T08':'Trưởng nhóm thử lỗi · tuyển mới','M09':'Giám sát sửa lỗi · tuyển mới',
  'G07':'Đối chiếu bản đồ, di chuyển và độ khó','S07':'Đối chiếu kỹ năng quái và trùm'}
 jobs={'candidate1':'Thi tuyển 1','candidate2':'Thi tuyển 2','candidate3':'Thi tuyển 3','brief':'Bản đầu','correct1':'Sửa lần 1','correct2':'Sửa lần 2','priorities':'Phân tích','assignment':'Đối chiếu sáu phương án','teach1':'Học lại lần 1','teach2':'Học lại lần 2','poses':'Tạo dáng','rehearsal':'Sửa chuyển động','accept':'Bỏ phiếu QA'}
 records=[get(p) for p in (out/'traces').glob('*.json')]
 rows=[]
 leads=get(out/'checks/lead-training.json')
 for who,name in names.items():
  group=sorted((r for r in records if r['role'].startswith(who.lower()+'-')),key=lambda r:r['time'])
  if not group:raise ValueError('Không có phiếu '+who)
  body=''
  for r in group:
   a1=r['answer']
   try:a1=json.dumps(json.loads(a1),ensure_ascii=False,indent=2)
   except ValueError:pass
   body+='<section><b>'+escape(('Thi từng tình huống' if r['key'].startswith('exam') else jobs.get(r['key'],r['key'])))+'</b> · '+escape(r['repo'])+'<pre>'+escape(a1)+'</pre></section>'
  if who in leads:
   body+='<p>'+('Hồ sơ thay thế đạt cả ba tình huống. Vị trí cũ đã được thu hồi.' if leads[who]['matched'] else 'Quản lý đã thay phần đề xuất không đạt bằng quy tắc kiểm tra.')+'</p><pre>'+escape(json.dumps(leads[who]['effective'],ensure_ascii=False))+'</pre>'
  if who in C:
   tests=get(out/'checks/work17.json')['rules'][who]
   body+='<p>'+str(tests['tested'])+' ca kiểm tra hàm. Số lỗi còn lại '+str(tests['failed'])+'</p>'
  if who in ('N11','H10','B12'):
   body+='<p>Bốn tư thế đã qua kiểm tra góc xoay thân, vai và đầu.</p>'
  rows.append('<details><summary><strong>'+who+'</strong> '+escape(name)+' <small>'+str(len(group))+' phiếu</small></summary>'+body+'</details>')
 result='Đạt kiểm tra tự động' if review['agrees'] else 'Cần xem lại kết quả'
 title='Avalon 17 · Sổ giao việc'
 head='''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'"><title>'''+title+'''</title>
 <style>html{background:#102021;color:#ebeee5;font:16px/1.6 system-ui}body{max-width:810px;margin:auto;padding:5vw}h1{font:clamp(25px,5vw,45px) Georgia;margin:10px 0}header,small,p{color:#b7ccc5}header,strong{color:#f0c888}details{border-top:1px solid #46605c;padding:10px 0}summary{cursor:pointer}strong{display:inline-block;width:3.3em}small{float:right}section{margin:1em 0}pre{background:#081414;color:#e8d9b5;padding:12px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}p{max-width:73ch}b{color:#cce6df}@media(max-width:490px){small{display:none}}@media print{html,p,small,header,strong{color:#111;background:white}}</style>
 <header>ĐỘI AI 7 MỚI • AVALON 17</header><h1>'''+result+'</h1>'
 headline=f'<b>{len(names)} hồ sơ · {len(set(r["repo"] for r in records))} mô hình dùng chung · {len(records)} phản hồi</b>'
 intro='<p>Đã kiểm tra %s bản đồ, %s vị trí quái và %s trùm. Mô phỏng kiểm tra %s điều kiện. Hai phiếu QA đối chiếu kết quả tự động. Hình ảnh và thao tác trình duyệt cần được thử riêng.</p>'%(summary['mapLayouts'],format(summary['boundarySlots'],',').replace(',','.'),summary['bosses'],format(summary['checks'],',').replace(',','.'))
 info='<p>Nhấn vào từng người để xem việc được giao và các câu trả lời. G là bản gốc, S là bản sao. Hồ sơ cùng mô hình dùng hướng dẫn và nhiệm vụ khác nhau. Hai hồ sơ GameDev viết hàm JavaScript. Các vai trò khác chọn thông số, góc xoay, chi tiết truyện hoặc duyệt kết quả trong phạm vi cho phép. Nhóm tích hợp Codex phát triển và kiểm thử phần mềm, hình ảnh và giao diện trên nền trò chơi có sẵn.</p>'
 put(out/'Doi-ngu.html',head+headline+intro+info+''.join(rows)+'</html>')


def replacements(out):
 out=prepare(out)
 import itertools
 new=get(ROOT/'external/replacements.json')
 hires={}
 for id,topics,duties,tests in (
  ('T08',['credits','restore','walking'],['recount','roundtrip','frames'],[
    'One monster gives credit twice after revival. Compare the count of distinct first kills against the credit total.',
    'Saving and loading loses an equipped weapon. Compare before save and after loading the same slot.',
    'Only the feet stand still on a moving character. Compare joints across successive pictures of the walk cycle.']),
  ('M09',['frames','credit','save'],['motion','combat','interface'],[
    'Broken shoulder animation during boss wind-up. Must edit skeletal joint timing.',
    'The fight logic awards an enemy kill twice. Must fix damage and death processing.',
    'The Save button on screen is covered by the inventory. Must fix the layout of the visible controls.'])):
  system=new[id]
  rules=('recount = count unique events. roundtrip = save then reload. frames = inspect animation images.' if id=='T08' else 'motion owns the skeleton and animation. combat owns fighting and death logic. interface owns buttons and layout.')
  # Evaluate each applicant with explicit alternative plans. Only perfect
  # matches can be delegated. Keep original receipts for unsuccessful applicants.
  history=[]
  for n,model in enumerate(['av','qa','gamedev']):
   import random
   orders=list(itertools.permutations(duties))
   random.Random(221+int(id[1:])+n*11).shuffle(orders)
   choices={k:list(x) for k,x in zip('ABCDEF',orders)}
   parts=[str(j+1)+'. '+sentence for j,sentence in enumerate(tests)]
   question=rules+'\n'+'\n'.join(parts)+'\nMatch the three issues in order. Choose the single plan with all three matches correct.\n'+'\n'.join(k+' = '+', '.join(v) for k,v in choices.items())+'\nReturn a JSON object. The value of plan must be the correct letter A to F.'
   key='candidate'+str(n+1)
   cfg=request_config(id.lower()+'-'+model,question,32,0,1551+n,system,a.obj(plan=list(choices)))
   if not trace_ready(out/'traces'/(id.lower()+'-'+model+'-'+key+'.json'),id.lower()+'-'+model,key,cfg,quarantine_bad=True):
    with a.reserve(out/'run'/'compute.lock'):
     print('assess',id,model,time.strftime('%T'),flush=True)
     with a.Worker(id,model,a.paths(model),out/'traces') as worker:
      worker.ask(key,question,limit=32,temp=0,seed=1551+n,system=system,schema=a.obj(plan=list(choices)))
   z=record(out,id,key)
   if z['role']!=id.lower()+'-'+model or z['request']['messages']!=[dict(role='system',content=system),dict(role='user',content=question)]:raise ValueError('Sai hồ sơ '+id)
   choice=json.loads(z['answer'])['plan']
   answer=choices[choice];score=sum(x==y for x,y in zip(answer,duties))
   history.append(dict(model=model,choice=choice,assignment=dict(zip(topics,answer)),score=score,accepted=score==3))
   put(out/'checks'/(id+'-candidates.json'),history)
   if score==3:break
  if not history[-1]['accepted']:assessOne(out,id,system,topics,duties,tests,rules,history)
  hired=history[-1]['accepted'];model=history[-1]['model']
  result=history[-1]['assignment'] if hired else None
  hires[id]=dict(profiles='external/agency/hiring.json',former='retired',applicants=history,matched=hired,effective=result,source=model if hired else 'unfilled')
  put(out/'run'/(id+'.json'),hires[id])
 put(out/'checks'/'lead-training.json',hires)
 put(out/'checks'/'triage.json',{id:r['effective'] for id,r in hires.items()})
 return hires


def assessOne(out,id,system,topics,duties,tests,rules,history):
 # Each specialist sees one incident at a time and must select the right tool.
 # No fallback answer is substituted in place of a model response.
 for model in ['reader_a','av','qa','gamedev']:
  import contextlib
  n=len(history)+1
  with contextlib.ExitStack() as stack:
   worker=None
   answers={}
   for j,(topic,issue) in enumerate(zip(topics,tests)):
    key='exam'+str(n)+chr(97+j)
    question='Choose the single most appropriate label for the following problem. Return JSON with one property named "label".\nAllowed labels:\n'+rules+'\nProblem: '+issue
    opts=list(duties[j%2:]+duties[:j%2])
    cfg=request_config(id.lower()+'-'+model,question,28,0,1277+n*3+j,system,a.obj(label=opts))
    if not trace_ready(out/'traces'/(id.lower()+'-'+model+'-'+key+'.json'),id.lower()+'-'+model,key,cfg,quarantine_bad=True):
     if worker is None:
      stack.enter_context(a.reserve(out/'run'/'compute.lock'))
      print('individual assessment',id,model,time.strftime('%T'),flush=True)
      worker=stack.enter_context(a.Worker(id,model,a.paths(model),out/'traces'))
     worker.ask(key,question,limit=28,temp=0,seed=1277+n*3+j,system=system,schema=a.obj(label=opts))
    z=record(out,id,key)
    if z['role']!=id.lower()+'-'+model or z['request']['messages']!=[dict(role='system',content=system),dict(role='user',content=question)]:raise ValueError('Đề thi không khớp '+id)
    answers[topic]=json.loads(z['answer'])['label']
  score=sum(answers[k]==v for k,v in zip(topics,duties))
  history.append(dict(model=model,assignment=answers,score=score,accepted=score==3))
  put(out/'checks'/(id+'-candidates.json'),history)
  if score==3:return

def qualified(out,id):
 path=out/'checks/lead-training.json'
 if not path.exists():return False
 lead=get(path).get(id,{})
 if not lead.get('matched') or not lead.get('applicants'):return False
 latest=lead['applicants'][-1]
 if latest.get('score')!=3 or not latest.get('accepted') or lead['source']!=latest.get('model'):return False
 required={'T08':{'credits':'recount','restore':'roundtrip','walking':'frames'},'M09':{'frames':'motion','credit':'combat','save':'interface'}}
 return lead['effective']==latest['assignment']==required[id] and get(out/'run'/(id+'.json'))==lead

def signoff(out,data):
 if not all(qualified(out,id) for id in ('T08','M09')):return False
 triage=get(out/'checks/triage.json')
 if any(triage[id]!=get(out/'run'/(id+'.json'))['effective'] for id in ('T08','M09')):return False
 tests={'recount':data.get('boundarySlots')==13200 and data.get('mapLayouts')==100,
        'roundtrip':0<data.get('saveSizeAtStart',0)<data.get('saveSizeAtEnd',0) and data.get('endingCombinations')==1024,
        'frames':data.get('poseFrames',0)>0 and data.get('moved')==13200 and len(set(data.get('walkKinds',[])))==12}
 rows=[]
 for topic,case in [('credits','credit'),('restore','save'),('walking','frames')]:
  check=triage['T08'][topic];owner=triage['M09'][case]
  rows.append(dict(issue=topic,test=check,passed=tests[check],assignOnFailure=owner,status='checked' if tests[check] else 'reopen'))
 put(out/'checks/lead-review.json',rows)
 return all(row['passed'] for row in rows)



def evidence_gate(out):
 """Gate actual Studio 18 receipts. T08/M09 candidate and fallback counts vary."""
 out=Path(out); expected={};problems=[]
 def require(pid,model,key):
  f=pid.lower()+'-'+model+'-'+key+'.json'
  if f in expected:problems.append('duplicate expected '+f)
  expected[f]=(pid,model,key)
 def load_or(path,default):
  try:return get(path)
  except (OSError,ValueError,TypeError) as exc:
   problems.append('missing/invalid '+path.name);return default
 roles=list(a.TEAM)
 for i,model in enumerate(roles,1):
  for prefix in 'GS':
   pid=prefix+str(i).zfill(2)
   if pid in ('G07','S07'):require(pid,model,'accept')
   elif pid in C:
    training=load_or(out/'checks/training.json',[])
    steps=[v.get('trace') for v in training if isinstance(v,dict) and v.get('actor')==pid]
    expected_steps=['brief','correct1','correct2'][:len(steps)]
    if not steps or steps!=expected_steps or len(steps)>3:problems.append('invalid training sequence '+pid)
    for key in expected_steps or ['brief']:require(pid,model,key)
   else:require(pid,model,'brief')
 for pid in ('H10','N11','B12'):
  require(pid,'av','brief');require(pid,'screenwriter','poses')
  row=load_or(out/'checks'/(pid+'-poses.json'),{})
  if row.get('issues'):require(pid,'av','rehearsal')
  if row.get('remaining')!=[]:problems.append('pose review not passed '+pid)
 leads=load_or(out/'checks/lead-training.json',{})
 for pid in ('T08','M09'):
  row=leads.get(pid,{})
  history=row.get('applicants',[])
  models=['av','qa','gamedev','reader_a','av','qa','gamedev']
  if not history or len(history)>len(models):problems.append('invalid applicant history '+pid);continue
  for i,entry in enumerate(history):
   model=models[i]
   if entry.get('model')!=model or (entry.get('accepted') is True and i!=len(history)-1):
    problems.append('invalid applicant order '+pid)
   if i<3:require(pid,model,'candidate'+str(i+1))
   else:
    for letter in 'abc':require(pid,model,'exam'+str(i+1)+letter)
  try:accepted=qualified(out,pid)
  except (ValueError,KeyError,TypeError,OSError):accepted=False
  if not accepted:problems.append('not qualified '+pid)
 traces=out/'traces'
 counts={pid:dict(need=0,valid=0) for pid in [*D,*C,'T08','M09','G07','S07']}
 seen=set()
 for filename,(pid,model,key) in expected.items():
  counts[pid]['need']+=1
  path=traces/filename
  try:
   if path.is_symlink() or not trace_ready(path,pid.lower()+'-'+model,key):raise ValueError('missing or invalid')
   stat=path.stat();identity=(stat.st_dev,stat.st_ino)
   if identity in seen:raise ValueError('duplicate physical receipt')
   seen.add(identity);counts[pid]['valid']+=1
  except (ValueError,OSError,KeyError,TypeError) as exc:problems.append(filename+': '+str(exc))
 for p in traces.glob('*.json'):
  if p.name not in expected:problems.append('unexpected active trace '+p.name)
 accepted=sum(v['need']>0 and v['valid']==v['need'] for v in counts.values())
 release='allow' if not problems and accepted==19 and len(counts)==19 else 'hold'
 receipt=dict(release=release,expected_profiles=19,accepted_profiles=accepted,expected_ballots=len(expected),ballots_with_evidence=sum(v['valid'] for v in counts.values()),profiles=counts,problems=problems,source='Studio 18 planned tasks, variable applicants and corrections; not archived 32')
 atomic_write_json(out/'checks/Nghiem-thu-ho-so.json',receipt)
 return receipt
