"""Studio 19: the 19 profiles build the story maps of Avalon.

The manager (this file) only sets tasks, grades answers against the design
brief (story19/spec.json), writes lessons, orders retakes and, when a profile
still fails, interviews replacement models. Every accepted value in a map
pack comes from a staff answer with a valid trace. Lessons are kept per
profile in story19/lessons and are read again on later runs.
"""
from pathlib import Path
import json,os,re,time,subprocess,shutil
import actors as a
from backend import trace_ready,request_config
ROOT=Path(__file__).resolve().parent
SPEC=ROOT/'story19'/'spec.json'
LESSONS=ROOT/'story19'/'lessons'
PACKS=ROOT/'story19'/'packs'
RETAKES=2
HIRE_ORDER=['qa','gamedev','reader_b','reader_a','av']
PROFILE_MODEL={}
for i,role in enumerate(['reader_a','reader_b','gamedev','literature','screenwriter','av','qa'],1):
 PROFILE_MODEL['G%02d'%i]=PROFILE_MODEL['S%02d'%i]=role
PROFILE_MODEL.update(H10='av',N11='av',B12='av',T08='qa',M09='qa')
VI=re.compile(r'[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]',re.I)
EN=re.compile(r'\b(the|and|you|your|with|this|that|village|will|must|have|monsters?|boss|arena|smith|market|shop|quest|chest|level|skill|map|story)\b',re.I)

def get(p):return json.loads(Path(p).read_text(encoding='utf8'))
def put(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_suffix(p.suffix+'.part');t.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8');t.replace(p)
def spec():return get(SPEC)
def short(boss):return boss.split(',')[0].split(' trên ')[0].strip()

# ---------------------------------------------------------------- lessons
def lessons(pid):
 p=LESSONS/(pid+'.json')
 return get(p) if p.exists() else []
def learn(pid,job,text,kind='lesson'):
 rows=lessons(pid)
 if not any(r['job']==job and r['text']==text for r in rows):
  rows.append(dict(job=job,kind=kind,text=text,time=time.strftime('%Y-%m-%d %H:%M')))
  put(LESSONS/(pid+'.json'),rows[-16:])
def system_for(pid,base,job):
 """The profile's own lessons, plus the latest answer a colleague got accepted for this job."""
 rows=[r for r in lessons(pid) if r['job']==job]
 notes=[r['text'] for r in rows if r.get('kind','lesson')=='lesson'][-4:]
 ex=[r['text'] for r in rows if r.get('kind')=='example'][-1:]
 base=base or ''
 if notes:base+=' Lessons from earlier work: '+' | '.join(notes)
 if ex:base+=' An accepted answer by a colleague on an earlier task (same format, different content): '+ex[0]
 return base or None
def split_problem(p):
 """Graders give (Vietnamese for the report, English hint for the worker); plain strings serve both."""
 return (p[0],p[1]) if isinstance(p,tuple) else (p,p)

# ---------------------------------------------------------------- one call
def ask(out,pid,model,key,prompt,schema,system,limit):
 role=pid.lower()+'-'+model
 if schema.get('type')!='object':schema=a.obj(**schema)
 seed=1900+sum(map(ord,key))%5000
 cfg=request_config(role,prompt,limit,.1,seed,system,schema)
 f=out/'traces'/(role+'-'+key+'.json')
 if not trace_ready(f,role,key,cfg,quarantine_bad=True):
  with a.reserve(out/'run'/'compute.lock'):
   print('story',pid,model,key,time.strftime('%T'),flush=True)
   try:
    with a.Worker(pid,model,a.paths(model),out/'traces') as w:
     w.ask(key,prompt,limit=limit,temp=.1,seed=seed,system=system,schema=schema)
   except ValueError as exc:
    return None,'Câu trả lời không đúng khuôn JSON: '+str(exc)[:120]
 z=get(f)
 if z['request']!=cfg:raise ValueError('Đề đã đổi '+key)
 return json.loads(z['answer']),None

def work_item(out,log,pid,job,key,prompt,schema,grade,system,limit=160):
 """Brief, up to two retakes with lessons, then replacement interviews."""
 history=[];hints=[];model=PROFILE_MODEL[pid];text=prompt;tries=[(pid,model,k) for k in ['brief']+['retake%d'%i for i in range(1,RETAKES+1)]]
 for who,mdl,step in tries+[(pid,m,'hire-'+m) for m in HIRE_ORDER if m!=model]:
  ans,err=ask(out,who,mdl,key+'-'+step,text,schema,system_for(pid,system,job),limit)
  raw=[(err,'Your reply was not valid JSON in the required shape. Reply with the JSON object only.')] if err else grade(ans)
  problems=[split_problem(p)[0] for p in raw]
  for p in raw:
   h=split_problem(p)[1]
   if h not in hints:hints.append(h)
  history.append(dict(profile=pid,model=mdl,step=step,answer=ans,problems=problems))
  if not problems:
   if step.startswith('hire'):
    learn(pid,job,'Replaced by '+mdl+' after failing: '+'; '.join(history[-2]['problems'])[:300])
    learn(pid,job,json.dumps(ans,ensure_ascii=False)[:420],kind='example')
   row=dict(profile=pid,job=job,key=key,passed=True,by=mdl,steps=[h['step'] for h in history],history=history)
   log.append(row);put(out/'checks'/'story19-work.json',log)
   return ans
  if step=='brief':learn(pid,job,'; '.join(problems)[:600])
  # every hint from every earlier attempt, so fixing one problem does not bring back another
  text=prompt+'\nEarlier answers to this task were rejected. Requirements you missed:\n'+'\n'.join('- '+h for h in hints[-12:])+'\nWrite a new answer that meets all of them. Do not copy these requirement lines into the answer.'
 row=dict(profile=pid,job=job,key=key,passed=False,by=None,steps=[h['step'] for h in history],history=history)
 log.append(row);put(out/'checks'/'story19-work.json',log)
 return None

# ---------------------------------------------------------------- graders
def choose_grade(keyed,label):
 def g(ans):
  bad=[]
  for f,(name,ok,why) in keyed.items():
   if ans.get(f) not in ok:bad.append((f'{label} "{name}": "{ans.get(f)}" sai, cần một trong {ok} ({why})',f'{f} ({name}): "{ans.get(f)}" does not fit. Reread its description and choose again from the list.'))
  return bad
 return g
def text_ok(s,need=(),lo=20,hi=220,field='text'):
 bad=[]
 if not isinstance(s,str):return [('không phải chuỗi',f'{field} must be a text string.')]
 s=s.strip()
 if len(s)<lo:bad.append((f'độ dài {len(s)}, cần {lo}-{hi} ký tự',f'{field} is too short: write one full sentence of at least {lo} characters.'))
 if len(s)>hi:bad.append((f'độ dài {len(s)}, cần {lo}-{hi} ký tự',f'{field} is too long: keep it under {hi} characters.'))
 letters=[c for c in s if c.isalpha()]
 if letters and len(VI.findall(s))/len(letters)<.08:bad.append(('phải viết tiếng Việt có dấu',f'{field} must be written in Vietnamese with full diacritics.'))
 if EN.search(s):bad.append((f'không dùng từ tiếng Anh ({EN.search(s).group(0)})',f'{field} must not contain English words such as "{EN.search(s).group(0)}"; use the Vietnamese word.'))
 if re.search(r'[<>{}\[\]\\`*#_|@]|https?:',s):bad.append(('không dùng ký hiệu đánh dấu hay liên kết',f'{field} must be plain text without markup or links.'))
 if re.search(r'ký tự|độ dài|phải nhắc|trùng câu|characters',s,re.I):bad.append(('chép lại lời nhận xét thay vì viết nội dung',f'{field} repeats the reviewer notes; write story text instead.'))
 for n in need:
  if n.lower() not in s.lower():bad.append((f'phải nhắc đến "{n}"',f'{field} must contain the exact words "{n}".'))
 return bad
def texts_grade(rules):
 def g(ans):
  bad=[];seen=set();prev=[]
  for f,(need,lo,hi) in rules.items():
   for vi,en in text_ok(ans.get(f),need,lo,hi,f):bad.append((f+': '+vi,en))
   v=(ans.get(f) or '').strip().lower() if isinstance(ans.get(f),str) else ''
   words=set(re.findall(r'\w+',v))
   if v in seen or any(len(words&o)/max(1,len(words|o))>.55 for o in prev):bad.append((f+': trùng hoặc gần trùng câu khác',f'{f} repeats another line; every line must say something different.'))
   seen.add(v);prev.append(words)
  return bad
 return g

# ---------------------------------------------------------------- the jobs
def jobs_for(s,n):
 m=s['maps'][n-1];mons=m['monsters'];mech=list(s['mechanics']);st=list(s['statuses'])
 brief=f"Avalon story map {n}: {m['name']} ({m['scenery']}). Boss: {m['boss']}."
 jobs=[]
 for pid,half,part in (('G02','a',mons[:5]),('S02','b',mons[5:])):
  fields={'m%d'%i:mech for i in range(1,len(part)+1)}
  keyed={'m%d'%i:(x['name'],x['mechanic'],x['skill']) for i,x in enumerate(part,1)}
  lines='\n'.join(f"m{i} = {x['name']}: {x['skill']}" for i,x in enumerate(part,1))
  menu='\n'.join(f'{k}: {v}' for k,v in s['mechanics'].items())
  jobs.append((pid,'mechanic',f'm{n:02d}-mech-'+half,brief+' Pick the game mechanic that matches each monster skill.\nMechanics:\n'+menu+'\nMonsters:\n'+lines,fields,choose_grade(keyed,'Cơ chế'),'You are a combat designer. Match each skill description to the mechanic that implements it. JSON only.',120))
 for pid,half,part in (('G01','a',mons[:5]),('S01','b',mons[5:])):
  fields={'s%d'%i:st for i in range(1,len(part)+1)}
  keyed={'s%d'%i:(x['name'],x['status'],x['skill']) for i,x in enumerate(part,1)}
  lines='\n'.join(f"s{i} = {x['name']}: {x['skill']}" for i,x in enumerate(part,1))
  menu='\n'.join(f'{k}: {v}' for k,v in s['statuses'].items())
  jobs.append((pid,'status',f'm{n:02d}-status-'+half,brief+' Choose the status effect each monster skill puts on the player. Use none when the skill adds no status.\nStatuses:\n'+menu+'\nMonsters:\n'+lines,fields,choose_grade(keyed,'Trạng thái'),'You are a combat designer. Read each skill and pick its status effect. JSON only.',110))
 pool=sorted({f for x in mons for f in x['fx']})
 keyed={'f%d'%i:(x['name'],x['fx'],x['skill']) for i,x in enumerate(mons,1)}
 lines='\n'.join(f"f{i} = {x['name']}: {x['skill']}" for i,x in enumerate(mons,1))
 jobs.append(('N11','effects',f'm{n:02d}-fx',brief+' Choose the pixel effect (category/name) that shows each monster skill.\n'+lines,{'f%d'%i:pool for i in range(1,11)},choose_grade(keyed,'Hiệu ứng'),'You are the creature visual designer. Effects are named category/name; pick the one that depicts the skill. JSON only.',260))
 others=sorted({p for x in s['maps'] if x['id']!=n for p in x['props']}-set(m['props']))
 decoys=others[(n*5)%max(1,len(others)-8):][:8]
 props=sorted(set(m['props'])|set(decoys))
 keyed={'p%d'%i:('đạo cụ '+str(i),m['props'],'cảnh: '+m['scenery']) for i in range(1,7)}
 def scene_grade(ans,g=choose_grade(keyed,'Cảnh quan')):
  bad=g(ans);vals=[ans.get('p%d'%i) for i in range(1,7)]
  if len(set(vals))<6:bad.append('sáu đạo cụ phải khác nhau')
  return bad
 jobs.append(('G06','scenery',f'm{n:02d}-props',brief+' Pick six different props that belong in this place.',{'p%d'%i:props for i in range(1,7)},scene_grade,'You are the environment artist. Choose props that fit the described place. JSON only.',90))
 weather=sorted({w for x in s['maps'] for w in x['weather']});crit=sorted({c for x in s['maps'] for c in x['critters']})
 keyed=dict(weather=('thời tiết',m['weather'],m['scenery']),critter=('sinh vật',m['critters'],m['scenery']))
 jobs.append(('S06','ambience',f'm{n:02d}-ambience',brief+' Choose the weather layer and the small background creature for this place.',dict(weather=weather,critter=crit),choose_grade(keyed,'Không khí'),'You are the ambience artist. JSON only.',60))
 ult={1:['fire/torch','explosions/big-explosion'],2:['nature/leaf-storm','nature/earth-spike'],3:['nature/poison-cloud','water/whirlpool'],4:['nature/quake','nature/boulder'],5:['shadow/hex-sigil','holy/smite'],6:['water/wave-crash','water/whirlpool'],7:['impacts/ground-slam','moves/sword-combo'],8:['ice/blizzard-vortex','ice/icicle-fall'],9:['fire/fire-breath','fire/meteor'],10:['lightning/lightning-strike','shadow/black-hole']}[n]
 pool=sorted({f for v in [ult]+[x['fx'] for x in mons] for f in v}|{'weather/cherry-blossoms','pickups/coin-spin','ui/confetti'})
 phases=['2','3'];expect='3' if n>=4 else '2'
 def boss_grade(ans):
  bad=choose_grade({'ultimate':(m['boss'],ult,'tuyệt chiêu phải hợp với trùm'),'phases':(m['boss'],[expect],'trùm từ map 4 có 3 giai đoạn, trước đó 2')},'Trùm')(ans)
  if ans.get('second') not in ['60','50','40']:bad.append(('second phải là 60, 50 hoặc 40','second must leave the boss enough health for its later phases: choose 60, 50 or 40.'))
  return bad
 jobs.append(('B12','boss',f'm{n:02d}-boss',brief+f' Design the boss ultimate. This boss is on map {n}. Bosses on maps 4-10 have 3 phases, bosses on maps 1-3 have 2. Choose ultimate effect, phase count and the HP percent where phase two starts.',dict(ultimate=pool,phases=phases,second=['70','60','50','40','30']),boss_grade,None,80))
 boss=short(m['boss']);nxt=m['next'] or 'Avalon'
 jobs.append(('G04','dialogue',f'm{n:02d}-lead',brief+f" Write three short lines in Vietnamese spoken by {m['lead']} to the hero Cai. l1 greets Cai and names this place ({m['name']}). l2 warns about {boss}. l3 tells Cai to go on to {nxt}. Each line 20-160 characters.",dict(l1={'type':'string','maxLength':170},l2={'type':'string','maxLength':170},l3={'type':'string','maxLength':170}),texts_grade(dict(l1=([m['name']],20,160),l2=([boss],20,160),l3=([nxt],20,160))),'Bạn là nhà văn viết lời thoại game nhập vai trung cổ bằng tiếng Việt có dấu. Chỉ trả về JSON.',260))
 jobs.append(('S04','dialogue',f'm{n:02d}-folk',brief+f" Write three different short lines in Vietnamese said by ordinary people of {m['name']} to Cai about their fear, their loss and their hope. 20-140 characters each.",dict(v1={'type':'string','maxLength':150},v2={'type':'string','maxLength':150},v3={'type':'string','maxLength':150}),texts_grade(dict(v1=((),20,140),v2=((),20,140),v3=((),20,140))),'Bạn là nhà văn viết lời thoại dân thường bằng tiếng Việt có dấu. Chỉ trả về JSON.',240))
 jobs.append(('G05','legend',f'm{n:02d}-legend',brief+f" After Cai defeats {boss}, travellers sit by a fire and tell a legend. Write it in Vietnamese, 120-420 characters. Mention {boss} and the road to {nxt}.",dict(legend={'type':'string','maxLength':440}),texts_grade(dict(legend=([boss,nxt],120,420))),'Bạn là người kể truyền thuyết. Viết tiếng Việt có dấu, giọng cổ tích, không dùng tiếng Anh. Chỉ trả về JSON.',420))
 jobs.append(('S05','quests',f'm{n:02d}-quests',brief+f" Write four quest log steps in Vietnamese. q1: talk to {m['lead']}. q2: open the storage chest (rương), visit the market (chợ) and the smith (thợ rèn). q3: defeat 30 monsters to open the boss arena. q4: defeat {boss}. 15-110 characters each.",dict(q1={'type':'string','maxLength':120},q2={'type':'string','maxLength':140},q3={'type':'string','maxLength':120},q4={'type':'string','maxLength':120}),texts_grade(dict(q1=([m['lead'].split()[-1]],15,110),q2=(('rương','chợ','rèn'),15,130),q3=(('30',),15,110),q4=([boss],15,110))),'Bạn viết nhật ký nhiệm vụ game bằng tiếng Việt có dấu. Ngắn, rõ việc. Chỉ trả về JSON.',240))
 icons=['chest','coin','anvil','bell','skull','leaf']
 keyed=dict(chest=('Rương kho đồ',['chest'],'cất đồ'),market=('Chợ',['coin'],'mua bán'),smith=('Thợ rèn',['anvil'],'rèn vũ khí'))
 jobs.append(('H10','service',f'm{n:02d}-signs',brief+' Choose the sign icon above each service in the safe camp: chest storage, market, smith.',dict(chest=icons,market=icons,smith=icons),choose_grade(keyed,'Biển hiệu'),None,50))
 return jobs

GAMEDEV={'G03':('monsterHP','map','Write function monsterHP(map) in JavaScript. map is an integer 1 to 10. Return Math.round(26 * 1.35^(map-1)). Use Math.round and Math.pow only, no loops or variables.',lambda n:round(26*1.35**(n-1))),
 'S03':('bossHP','map','Write function bossHP(map) in JavaScript. map is an integer 1 to 10. Return Math.round(280 * 1.4^(map-1)). Use Math.round and Math.pow only, no loops or variables.',lambda n:round(280*1.4**(n-1)))}
def inspect19(pid,js):
 name,arg,_,fn=GAMEDEV[pid]
 node=Path(os.environ.get('DOI7_NODE') or shutil.which('node')).absolute()
 want=[fn(n) for n in range(1,11)]
 r=subprocess.run([str(node),'--permission','--allow-fs-read='+str(ROOT),'--disable-proto=throw',str(ROOT/'story19'/'inspector19.cjs')],cwd=ROOT,input=json.dumps(dict(name=name,arg=arg,js=js,want=want)).encode(),timeout=15,capture_output=True,check=True)
 return json.loads(r.stdout)
def code_job(out,log,pid):
 name,arg,order,fn=GAMEDEV[pid]
 def grade(ans):
  res=inspect19(pid,a.code(ans.get('code','')))
  return [] if not res['failed'] else ['hàm sai: '+json.dumps(res,ensure_ascii=False)[:300]]
 ans=work_item(out,log,pid,'code',f'{name}',order+' Return JSON {"code": "<the function>"}.',dict(code={'type':'string','maxLength':400}),grade,'One JavaScript function only, inside JSON. No comments.',220)
 return a.code(ans['code']) if ans else None

def review(out,log,pid,checks):
 """QA: vote on the measured facts of the assembled pack."""
 q='Measured results for the story pack: '+json.dumps(checks)+'. If every value is true, verdict pass, otherwise fail.'
 expect='pass' if all(checks.values()) else 'fail'
 ans=work_item(out,log,pid,'review','review-'+'-'.join(sorted(checks)),q,dict(verdict=['pass','fail']),lambda x:[] if x.get('verdict')==expect else ['phiếu sai: kết quả đo là '+json.dumps(checks)],'Verify measured game test results. JSON only.',32)
 return ans and ans['verdict']
def triage(out,log,pid,failures):
 """Leads route each failure to the owner profile."""
 owners=sorted(PROFILE_MODEL)
 if not failures:failures=[dict(profile='S04',job='dialogue',problem='câu thoại có từ tiếng Anh')]
 items=failures[:4]
 q='Each problem must go back to the profile that made it.\n'+'\n'.join(f"t{i}: job {x['job']} key {x.get('key','')}: {x['problem'][:120]}" for i,x in enumerate(items,1))+'\nJob owners: mechanic key ending -a=G02, mechanic key ending -b=S02, status key ending -a=G01, status key ending -b=S01, effects=N11, scenery=G06, ambience=S06, boss=B12, dialogue=G04/S04, legend=G05, quests=S05, service=H10, code=G03/S03, review=G07/S07.'
 if pid=='M09':
  q='Choose the remedy for each problem: lesson (first mistake), retake (lesson given, still wrong), replace (still wrong after retakes).\n'+'\n'.join(f"t{i}: {x['problem'][:120]} after {x.get('tries',1)} attempts" for i,x in enumerate(items,1))
  opts=['lesson','retake','replace'];want={f't{i}':['lesson','retake','replace'][min(2,x.get('tries',1)-1)] for i,x in enumerate(items,1)}
 else:
  opts=owners;want={f't{i}':x['profile'] for i,x in enumerate(items,1)}
 ans=work_item(out,log,pid,'triage','triage',q,{k:opts for k in want},lambda x:[f'{k}: {x.get(k)} sai, đúng là {v}' for k,v in want.items() if x.get(k)!=v],'You are the team lead. Route problems correctly. JSON only.',80)
 return ans

# ---------------------------------------------------------------- the run
def work(out,n):
 out=Path(out);a.BASE=out
 for d in ('run','checks','traces'):(out/d).mkdir(parents=True,exist_ok=True)
 s=spec();m=s['maps'][n-1];log=[]
 answers={}
 for pid,job,key,prompt,fields,grade,system,limit in jobs_for(s,n):
  answers[key.split('-',1)[1]]=work_item(out,log,pid,job,key,prompt,fields,grade,system or 'Choose values only from the schema. JSON only.',limit)
 code={pid:code_job(out,log,pid) for pid in GAMEDEV}
 pack=assemble(s,n,answers,code,log)
 checks=measure(pack)
 votes={pid:review(out,log,pid,{k:v for k,v in checks.items() if (k in ('monsters','mechanics','effects','stats')) == (pid=='G07')}) for pid in ('G07','S07')}
 failures=[dict(profile=r['profile'],job=r['job'],key=r['key'],problem='; '.join(h['problems'][0] for h in r['history'] if h['problems'])[:200] or 'đạt',tries=len(r['steps'])) for r in log if len(r['steps'])>1]
 leads={pid:triage(out,log,pid,failures) for pid in ('T08','M09')}
 pack['votes']=votes;pack['checks']=checks
 put(out/'run'/('map%02d.json'%n),pack)
 gate=evidence19(out,n,log)
 return pack,gate,log

def assemble(s,n,ans,code,log):
 m=s['maps'][n-1];mons=[]
 for x in m['monsters']:
  mons.append(dict(id=x['id'],name=x['name'],skill=x['skill']))
 def pick(job,i,f):
  key=f'm{n:02d}-{job}'+('-'+'ab'[i] if job in ('mech','status') else '')
  rows=[r for r in log if r['key']==key]
  if not rows or not rows[0]['passed']:return None
  return rows[0]['history'][-1]['answer'].get(f)
 for i,x in enumerate(mons):
  part=0 if i<5 else 1
  x['mechanic']=pick('mech',part,'m%d'%(i%5+1));x['status']=pick('status',part,'s%d'%(i%5+1));x['fx']=pick('fx',0,'f%d'%(i+1))
 g=lambda job:next((r['history'][-1]['answer'] for r in log if r['key']==f'm{n:02d}-{job}' and r['passed']),None)
 hp=fn_value(code.get('G03'),'monsterHP',n);boss_hp=fn_value(code.get('S03'),'bossHP',n)
 d=m['difficulty']
 return dict(format='avalon-story-pack-19',map=n,name=m['name'],scenery=m['scenery'],boss=m['boss'],lead=m['lead'],next=m['next'],
  stats=dict(level=d['level'],hp=hp,damage=d['damage'],speed=d['speed'],bossHP=boss_hp,cooldown=d['cooldown']),
  monsters=mons,props=[(g('props') or {}).get('p%d'%i) for i in range(1,7)] if g('props') else None,ambience=g('ambience'),
  bossDesign=g('boss'),lead_lines=g('lead'),folk=g('folk'),legend=(g('legend') or {}).get('legend'),quests=g('quests'),signs=g('signs'),
  authors={r['key']:dict(profile=r['profile'],model=r['by'],steps=r['steps']) for r in log})
def fn_value(js,name,n):
 if not js:return None
 node=Path(os.environ.get('DOI7_NODE') or shutil.which('node')).absolute()
 r=subprocess.run([str(node),'--permission','--allow-fs-read='+str(ROOT),'--disable-proto=throw',str(ROOT/'story19'/'inspector19.cjs')],cwd=ROOT,input=json.dumps(dict(name=name,arg='map',js=js,want=[0]*10)).encode(),timeout=15,capture_output=True,check=True)
 vals=json.loads(r.stdout).get('values') or []
 return vals[n-1] if len(vals)==10 else None
def measure(p):
 mons=p['monsters']
 return dict(monsters=len(mons)==10,mechanics=all(x.get('mechanic') for x in mons),effects=all(x.get('fx') for x in mons),stats=p['stats']['hp'] is not None and p['stats']['bossHP'] is not None,
  scenery=bool(p['props']) and bool(p['ambience']),boss=bool(p['bossDesign']),texts=all([p['lead_lines'],p['folk'],p['legend'],p['quests']]),signs=bool(p['signs']))

def evidence19(out,n,log):
 problems=[];seen={}
 for r in log:
  if not r['passed']:problems.append('chưa đạt '+r['key']+' ('+r['profile']+')')
 for f in (out/'traces').glob('*.json'):
  z=get(f);role=z.get('role','')
  if trace_ready(f,role,z.get('key','')):seen.setdefault(role.split('-')[0].upper(),0);seen[role.split('-')[0].upper()]+=1
  else:problems.append('vết hỏng '+f.name)
 missing=sorted(set(PROFILE_MODEL)-set(seen))
 if missing:problems.append('chưa làm việc: '+', '.join(missing))
 replaced=sorted({r['profile']+'→'+r['by'] for r in log if r['passed'] and r['steps'][-1].startswith('hire')})
 receipt=dict(map=n,release='allow' if not problems else 'hold',profiles=len(seen),expected_profiles=19,traces=sum(seen.values()),replaced=replaced,problems=problems)
 put(out/'checks'/'Nghiem-thu-cot-truyen.json',receipt)
 if receipt['release']=='allow':put(PACKS/('map%02d.json'%n),get(out/'run'/('map%02d.json'%n)))
 return receipt

def next_map(choice=None):
 if choice:
  n=int(choice)
  if not 1<=n<=10:raise ValueError('Map 1-10')
  return n
 done={int(p.stem[3:]) for p in PACKS.glob('map*.json')}
 return next((n for n in range(1,11) if n not in done),10)
