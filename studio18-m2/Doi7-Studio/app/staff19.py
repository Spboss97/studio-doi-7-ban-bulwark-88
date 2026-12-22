"""Studio 19: the team builds the story maps of Avalon, in English.

Roles follow the team's own assignment on Drive (Phân vai đội AI GameDev):
QA checks and returns work, it never does another role's work. The story text
comes from the approved script (story19/script_en.json). The team works and is
graded in English only. When the English pack passes, the translator (D13,
a Vietnamese-capable model) translates the player-facing text into Vietnamese.
When a staff member still fails after its retakes, a strong assistant model
(Qwen3-8B) helps that same profile on that same job: it starts from the staff
member's last draft and the reviewer notes. It never takes another role's job.
The manager (this file) sets tasks, grades, writes lessons and orders retakes.
"""
from pathlib import Path
import json,os,re,time,subprocess,shutil,threading
import actors as a
from backend import trace_ready,request_config
ROOT=Path(__file__).resolve().parent
SPEC=ROOT/'story19'/'spec.json'
SCRIPT=ROOT/'story19'/'script_en.json'
TRANSLATOR=ROOT/'story19'/'translator.json'
LESSONS=ROOT/'story19'/'lessons'
PACKS=ROOT/'story19'/'packs'
RETAKES=2
ASSISTS=2   # tries by the role's assistant after the staff member's own retakes
PROFILE_MODEL={}
for i,role in enumerate(['reader_a','reader_b','gamedev','literature','screenwriter','av','qa'],1):
 PROFILE_MODEL['G%02d'%i]=PROFILE_MODEL['S%02d'%i]=role
PROFILE_MODEL.update(H10='av',N11='av',B12='av',T08='qa',M09='qa',D13='translator')
ROSTER=ROOT/'story19'/'roster.json'   # who holds a job after the staff exam (story19/exam19.py)
def roster():
 try:return json.loads(ROSTER.read_text(encoding='utf8'))
 except (OSError,ValueError):return {}
PROFILE_MODEL.update({p:m for p,m in roster().get('jobs',{}).items() if p in PROFILE_MODEL})
HELPER=dict(roster().get('assistants',{}))   # whose assistant is not the usual one
# The approved script replaces the writing stage, so these profiles get no story19 job.
IDLE={'G04','S04','G05','S05'}
MECH_EN={'dash':'rushes or charges at the player','shoot':'fires one projectile from range','volley':'fires several projectiles in a fan or in waves','lob':'hits a warned area after a short delay','trail':'leaves a harmful trail or ground behind it',
 'heal_allies':'heals nearby monsters','buff_allies':'gives nearby monsters speed, armor or damage','summon':'calls more monsters','explode':'explodes, usually when it dies','steal':'steals an item and runs away',
 'front_shield':'blocks attacks from the front','shell':'hides and takes no damage for a while','drain':'drains the player to heal itself','blink':'teleports, often behind the player, then strikes','pull':'pulls the player closer',
 'charm':'lures the player toward it','reflect':'reflects attacks or projectiles','revive':'brings a fallen monster back','split':'splits into smaller monsters','stealth':'turns invisible, then ambushes',
 'mark':'marks the player to take extra damage','combo':'strikes in a chain of several hits','swarm':'many small ones rush in together','burrow':'digs underground and bursts up under the player'}
STATUS_EN={'none':'no status','burn':'burning damage over time','bleed':'bleeding damage over time','poison':'poison damage over time','slow':'moves slower','root':'cannot move','stun':'cannot act briefly','sleep':'falls asleep until hit','blind':'vision is darkened','confuse':'controls are reversed','silence':'skills are locked','freeze':'frozen in place','knockback':'pushed away'}
VI=re.compile(r'[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]',re.I)
EN=re.compile(r'\b(the|and|you|your|with|this|that|village|will|must|have|monsters?|boss|arena|smith|market|shop|quest|chest|level|skill|map|story)\b',re.I)

def get(p):return json.loads(Path(p).read_text(encoding='utf8'))
def put(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_suffix(p.suffix+'.part');t.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8');t.replace(p)
def spec():
 """Answer keys from spec.json, with every text the team reads in English from the script."""
 s=get(SPEC);en=get(SCRIPT)
 for m,e in zip(s['maps'],en['maps']):
  m['vi']={k:m[k] for k in ('name','scenery','boss','lead','next')}
  m['vi']['monsters']=[x['name'] for x in m['monsters']]
  for k in ('name','scenery','boss','boss_short','lead','next','script','art'):m[k]=e[k]
  for x,(name,skill) in zip(m['monsters'],e['monsters']):x['name'],x['skill']=name,skill
 s['mechanics'],s['statuses']=MECH_EN,STATUS_EN
 return s
def ensure_translator():
 """Register the translator model next to the seven team models without changing upgrade/models.json."""
 import backend
 backend.CONFIG.setdefault('translator',get(TRANSLATOR))
def ensure_assistant():
 """The assistant uses the same strong model file as the translator."""
 import backend
 ensure_translator();backend.CONFIG.setdefault('assistant',backend.CONFIG['translator'])
 backend.CONFIG.setdefault('newcomer',get(ROOT/'story19'/'newcomer.json'))
def helper_for(pid):
 """The assistant of a profile: never the same model as the staff member itself."""
 mine=PROFILE_MODEL[pid];h=HELPER.get(pid,'assistant')
 if {mine,h}<={'assistant','translator'} or mine==h:h='newcomer' if mine in ('assistant','translator') and HELPER else 'assistant' if mine=='newcomer' else None
 return h

# ---------------------------------------------------------------- lessons
def lessons(pid):
 p=LESSONS/(pid+'.json')
 return get(p) if p.exists() else []
LESSON_LOCK=threading.Lock()   # several maps may run at once in one Studio turn
def learn(pid,job,text,kind='lesson',key=None):
 with LESSON_LOCK:
  rows=lessons(pid)
  if not any(r['job']==job and r['text']==text for r in rows):
   rows.append(dict(job=job,kind=kind,key=key,text=text,time=time.strftime('%Y-%m-%d %H:%M')))
   put(LESSONS/(pid+'.json'),rows[-16:])
STUDY=ROOT/'story19'/'study'
def study_for(job):
 """Study notes the manager collected for this kind of job (story19/study/*.json); they carry over to later games."""
 out=[]
 for f in sorted(STUDY.glob('*.json')) if STUDY.is_dir() else []:
  try:d=json.loads(f.read_text(encoding='utf8'))
  except (OSError,ValueError):continue
  if job in d.get('jobs',[]):out+=d.get('principles',[])
 return out
COACH=ROOT/'story19'/'coach.json'
def coach_for(pid):
 """The manager's own coaching of this profile: working rules that hold on every map and in later games."""
 try:return get(COACH)['staff'].get(pid,[])
 except (OSError,ValueError,KeyError):return []
def system_for(pid,base,job,key=None):
 """The profile's own lessons (English hints) for this job, after the studio's study notes for it."""
 notes=[r['text'] for r in lessons(pid) if r['job']==job and r.get('kind','lesson')=='lesson' and key and r.get('key')==key and not VI.search(r['text'])][-2:]   # a correction about one monster only helps when the same job comes back
 base=base or ''
 study=study_for(job);coach=coach_for(pid)
 if coach:base+=' How to work: '+' '.join(coach)
 if study:base+=' Studio study notes on good game maps: '+' '.join(study)
 if notes:base+=' Lessons from your earlier work: '+' | '.join(notes)
 return base or None
def split_problem(p):
 """Graders give (Vietnamese for the report, English hint for the worker); plain strings serve both."""
 return (p[0],p[1]) if isinstance(p,tuple) else (p,p)

# ---------------------------------------------------------------- one call
LIVE=threading.local()   # one loaded server per map thread
def live_worker(out,pid,model):
 """Keep one model server loaded while the same profile works (brief, retakes, assists)."""
 role=pid.lower()+'-'+model
 if getattr(LIVE,'role',None)!=role:
  release()
  w=a.Worker(pid,model,a.paths(model),out/'traces');w.__enter__()
  LIVE.role,LIVE.worker=role,w
 return LIVE.worker
def release():
 w=getattr(LIVE,'worker',None);LIVE.worker=LIVE.role=None
 if w is not None:w.__exit__(None,None,None)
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
    live_worker(out,pid,model).ask(key,prompt,limit=limit,temp=.1,seed=seed,system=system,schema=schema)
   except ValueError as exc:
    return None,'Câu trả lời không đúng khuôn JSON: '+str(exc)[:120]
   except BaseException:
    release();raise
 z=get(f)
 if z['request']!=cfg:raise ValueError('Đề đã đổi '+key)
 return json.loads(z['answer']),None

def work_item(out,log,pid,job,key,prompt,schema,grade,system,limit=160,assist=True,focus=None):
 """Brief and up to two retakes with lessons; then the profile's assistant helps on the same job."""
 plain=prompt;full=schema;kept={};banned={}   # answers that passed are locked; a retake asks only what is still wrong
 prompt=prompt+allowed(schema)
 history=[];hints=[];model=PROFILE_MODEL[pid];text=prompt;tries=[(pid,model,k) for k in ['brief']+['retake%d'%i for i in range(1,RETAKES+1)]]
 helper=helper_for(pid) if assist else None
 if helper:
  ensure_assistant();tries+=[(pid,helper,'assist%d'%i) for i in range(1,ASSISTS+1)]
 for who,mdl,step in tries:
  sysmsg=system_for(pid,system,job,key)
  if step.startswith('assist'):
   sysmsg=f'You are the assistant of staff member {pid} ({model}). Help with this one task only and keep to the job as briefed.\n'+sysmsg
   if step=='assist1' and not kept and history and history[-1]['answer'] is not None:
    text+='\nThe staff member\'s last draft was:\n'+json.dumps(history[-1]['answer'],ensure_ascii=False)[:900]+'\nFix that draft so it meets every requirement.'
  ans,err=ask(out,who,mdl,key+'-'+step,text,schema,sysmsg,limit)
  if kept and isinstance(ans,dict):ans={**kept,**{k:v for k,v in ans.items() if k in schema}}
  raw=[(err,'Your reply was not valid JSON in the required shape. Reply with the JSON object only.')] if err else grade(ans)
  problems=[split_problem(p)[0] for p in raw]
  for p in raw:
   h=split_problem(p)[1]
   if h not in hints:hints.append(h)
  history.append(dict(profile=pid,model=mdl,step=step,answer=ans,problems=problems))
  if not problems:
   if step.startswith('assist'):learn(pid,job,'An assistant fixed this after the retakes. Its passing answer was: '+json.dumps(ans,ensure_ascii=False)[:300],kind='note',key=key)
   row=dict(profile=pid,job=job,key=key,passed=True,by=mdl,steps=[h['step'] for h in history],history=history)
   log.append(row);put(out/'checks'/'story19-work.json',log)
   return ans
  if step=='brief':learn(pid,job,' '.join(split_problem(p)[1] for p in raw)[:600],key=key)
  if err and kept:continue   # an unreadable reply changes nothing: ask the same open questions again
  open_=failed_fields(full,raw) if isinstance(ans,dict) else None
  if open_:
   for k in open_:
    if isinstance(full[k],list) and ans.get(k) in full[k]:banned.setdefault(k,set()).add(ans[k])
   kept={k:v for k,v in ans.items() if k in full and k not in open_}
   schema={k:([v for v in full[k] if v not in banned.get(k,())] or full[k]) if isinstance(full[k],list) else full[k] for k in full if k in open_}
   text=(focus(list(schema)) if focus else plain)+allowed(schema)
   if kept and not focus:text+='\nAlready accepted, do not answer these again: '+', '.join(f'{k}={v}' for k,v in kept.items())+'.'
   text+='\nStill wrong:\n'+'\n'.join('- '+split_problem(p)[1] for p in raw)+'\nAnswer only: '+', '.join(schema)+'.'
   continue
  schema=full;kept={}
  # every hint from every earlier attempt, so fixing one problem does not bring back another
  text=prompt+'\nEarlier answers to this task were rejected. Requirements you missed:\n'+'\n'.join('- '+h for h in hints[-12:])+'\nWrite a new answer that meets all of them. Do not copy these requirement lines into the answer.'
 row=dict(profile=pid,job=job,key=key,passed=False,by=None,steps=[h['step'] for h in history],history=history)
 log.append(row);put(out/'checks'/'story19-work.json',log)
 return None

FIELD=re.compile(r'(\w+)(?: \(|:| must | is too | repeats )')
def failed_fields(schema,raw):
 """The fields the reviewer rejected, or None when a problem concerns the answer as a whole."""
 if not isinstance(schema,dict) or schema.get('type')=='object':return None
 out=[]
 for p in raw:
  hit=FIELD.match(split_problem(p)[1])
  if not hit or hit.group(1) not in schema:return None
  out.append(hit.group(1))
 return set(out)

def allowed(schema):
 """Spell out the allowed values: the model does not see the JSON schema, only this text."""
 if not isinstance(schema,dict) or schema.get('type')=='object':return ''
 groups={}
 for f,v in schema.items():
  if isinstance(v,list):groups.setdefault(tuple(v),[]).append(f)
 if not groups:return ''
 return '\nAnswer with a JSON object. Allowed values:\n'+'\n'.join(', '.join(fs)+': one of '+', '.join(vals) for vals,fs in groups.items())
# ---------------------------------------------------------------- graders
STATUS_FX={'burn':'burning','bleed':'bleeding','poison':'poisoned','slow':'slowed','stun':'stunned','confuse':'confused','charm':'charmed','curse':'cursed','root':'slowed','freeze':'slowed'}
def fx_ok(x,pool):
 """Accepted effects: the keyed ones, the status effect the monster inflicts, and any effect whose name the skill text says outright."""
 ok=list(x['fx'])
 for st in x.get('status') or []:
  v=STATUS_FX.get(st)
  if v and 'status/'+v in pool and 'status/'+v not in ok:ok.append('status/'+v)
 # same family as a keyed effect (fire/flame-pillar keyed: fire/fire-ring also shows the lava), and the element of the status
 fam={k.split('/')[0] for k in x['fx']}-{'status','ui','impacts','spawn'}
 fam|={({'burn':'fire','freeze':'ice'}).get(st) for st in x.get('status') or []}-{None}
 for f in pool:
  if f.split('/')[0] in fam and f not in ok:ok.append(f)
 words=set(re.findall(r'[a-z]+',x['skill'].lower()))
 for f in pool:
  name=f.split('/',1)[1].split('-')
  if all(w in words or w+'s' in words or w+'es' in words for w in name) and f not in ok:ok.append(f)
 return ok
LAYOUTS=['grove','boulders','ruins','canyon','mixed'];DENSITIES=['sparse','normal','dense']
FIT=[('grove',r'forest|wood|grove|tree|orchard|marsh|swamp|garden|meadow'),('boulders',r'mine|cave|rock|stone|quarry|crystal|ice|snow|lava|volcan'),
 ('ruins',r'ruin|castle|chapel|cathedral|church|abbey|wall|town|temple|keep|fort|tower|crypt|tomb|graveyard'),('canyon',r'canyon|cliff|mountain|pass|gorge|ravine|coast|shore')]
def layout_fit(text):
 """Layouts that suit the place, from the words of its description."""
 return [k for k,rx in FIT if re.search(rx,text,re.I)]
def layout_grade(fit):
 def g(ans):
  bad=[];L=[ans.get('s%d'%b) for b in range(2,10)];D={b:ans.get('d%d'%b) for b in range(2,10)}
  for f in [f'{p}{b}' for p in 'sd' for b in range(2,10)]:
   if ans.get(f) not in (LAYOUTS if f[0]=='s' else DENSITIES):bad.append((f'{f} thiếu hoặc sai giá trị',f'{f} must be one of the allowed values.'))
  for b in range(2,9):
   if L[b-2] and L[b-2]==L[b-1]:bad.append((f's{b} và s{b+1} trùng bố cục {L[b-2]}',f's{b+1}: neighbouring stages s{b} and s{b+1} both use "{L[b-2]}"; give s{b+1} a different layout.'))
  if len({x for x in L if x})<4:bad.append(('dùng chưa đủ 4 bố cục khác nhau','Use at least 4 different layouts across s2-s9.'))
  if D[2]=='dense':bad.append(('d2 không được dày','d2: the first hunting ground must not be "dense".'))
  for b in (7,8,9):
   if D[b]=='sparse':bad.append((f'd{b} không được thưa',f'd{b}: late stages must not be "sparse".'))
  if fit and sum(x in fit for x in L)<2:bad.append(('chưa đủ 2 ải hợp với nơi chốn',f'At least two of s2-s9 must use {" or ".join(fit)}, which suit this place.'))
  return bad
 return g
def choose_grade(keyed,label):
 def g(ans):
  bad=[]
  for f,(name,ok,why) in keyed.items():
   if ans.get(f) not in ok:bad.append((f'{label} "{name}": "{ans.get(f)}" sai, cần một trong {ok} ({why})',f'{f} ({name}): never answer "{ans.get(f)}" again. Reread "{why}" and pick a different value from the list.'))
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
 if re.search(r'\b(mày|tao|tớ)\b',s,re.I):bad.append(('xưng hô suồng sã',f'{field} uses rude or childish pronouns: use "bạn" for the player, or "anh" and "em" when Elen speaks to Cai.'))
 if re.search(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]',s):bad.append(('lẫn chữ Hán, Nhật hoặc Hàn',f'{field} must contain only Vietnamese letters, no Chinese, Japanese or Korean characters.'))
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
 brief=f"Avalon story map {n} of 10: {m['name']} ({m['scenery']}). Boss: {m['boss']}."
 art=' '+m['art']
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
  jobs.append((pid,'status',f'm{n:02d}-status-'+half,brief+' Choose the status effect each monster skill puts on the player. Use none when the skill adds no status: a monster that shields itself, hides, teleports, summons or strengthens its friends puts nothing on the player.\nStatuses:\n'+menu+'\nMonsters:\n'+lines,fields,choose_grade(keyed,'Trạng thái'),'You are a combat designer. Read each skill and pick its status effect. JSON only.',110))
 pool=sorted({f for x in mons for f in x['fx']});looks=get(ROOT/'story19'/'effects_en.json')
 # N11 gets two halves of five (f1-f5, f6-f10) like the mechanic and status jobs, so one slip does not sink ten answers.
 for half,lo in (('a',0),('b',5)):
  part=list(enumerate(mons,1))[lo:lo+5]
  keyed={'f%d'%i:(x['name'],fx_ok(x,pool),x['skill']) for i,x in part}
  lines='\n'.join(f"f{i} = {x['name']}: {x['skill']}" for i,x in part)
  jobs.append(('N11','effects',f'm{n:02d}-fx-'+half,brief+' Choose the pixel effect (category/name) that shows each monster skill.\nEffects and what they look like:\n'+'\n'.join(f'{f}: {looks[f]}' for f in pool)+'\nMonsters:\n'+lines,{'f%d'%i:pool for i,_ in part},choose_grade(keyed,'Hiệu ứng'),'You are the creature visual designer. Effects are named category/name; pick the one that depicts the skill. JSON only.',160))
 others=sorted({p for x in s['maps'] if x['id']!=n for p in x['props']}-set(m['props']))
 decoys=others[(n*5)%max(1,len(others)-8):][:8]
 props=sorted(set(m['props'])|set(decoys))
 keyed={'p%d'%i:('prop '+str(i),m['props'],'the place: '+m['scenery']) for i in range(1,7)}
 def scene_grade(ans,g=choose_grade(keyed,'Cảnh quan')):
  bad=g(ans);vals=[ans.get('p%d'%i) for i in range(1,7)]
  if len(set(vals))<6:bad.append(('sáu đạo cụ phải khác nhau','The six props p1-p6 must all be different values.'))
  return bad
 jobs.append(('G06','scenery',f'm{n:02d}-props',brief+art+' Pick six different props that belong in this place.',{'p%d'%i:props for i in range(1,7)},scene_grade,'You are the environment artist. Choose props that fit the described place. JSON only.',90))
 # stage layouts for the eight hunting grounds (2-9), built by the game with rot.js
 fit=layout_fit(m['scenery']+' '+m['name']+' '+' '.join(m['props']))
 lay_fields={**{'s%d'%b:LAYOUTS for b in range(2,10)},**{'d%d'%b:DENSITIES for b in range(2,10)}}
 rules=('Rules: 1) two neighbouring stages never share a layout; 2) use at least 4 different layouts across s2-s9; '
  '3) d2 is not "dense", and d7, d8, d9 are not "sparse" (the hunt gets harder); '+(f'4) at least two stages use a layout that suits this place: {" or ".join(fit)}.' if fit else '4) any layout may suit this place.'))
 menu='Layouts: grove = tree groves shaped by noise; boulders = clusters of rocks like cave blobs; ruins = broken walls around old rooms; canyon = rock walls along the top and bottom with a corridor between; mixed = a little of everything.'
 jobs.append(('G06','layout',f'm{n:02d}-layout',brief+art+' Lay out the eight hunting grounds of this chapter (stages 2 to 9). For each stage s2-s9 choose a layout, and for each d2-d9 its obstacle density.\n'+menu+'\n'+rules,lay_fields,layout_grade(fit),'You are the level designer. Make every hunting ground feel different while fitting the place. JSON only.',140))
 weather=sorted({w for x in s['maps'] for w in x['weather']});crit=sorted({c for x in s['maps'] for c in x['critters']})
 keyed=dict(weather=('weather',m['weather'],'the place: '+m['scenery']),critter=('critter',m['critters'],'the place: '+m['scenery']))
 jobs.append(('S06','ambience',f'm{n:02d}-ambience',brief+art+' Choose the weather layer and the small background creature for this place.',dict(weather=weather,critter=crit),choose_grade(keyed,'Không khí'),'You are the ambience artist. JSON only.',60))
 ult={1:['fire/torch','explosions/big-explosion'],2:['nature/leaf-storm','nature/earth-spike'],3:['nature/poison-cloud','water/whirlpool'],4:['nature/quake','nature/boulder'],5:['shadow/hex-sigil','holy/smite'],6:['water/wave-crash','water/whirlpool'],7:['impacts/ground-slam','moves/sword-combo'],8:['ice/blizzard-vortex','ice/icicle-fall'],9:['fire/fire-breath','fire/meteor'],10:['lightning/lightning-strike','shadow/black-hole']}[n]
 pool=sorted({f for v in [ult]+[x['fx'] for x in mons] for f in v}|{'weather/cherry-blossoms','pickups/coin-spin','ui/confetti'})
 phases=['2','3'];expect='3' if n>=4 else '2'
 def boss_grade(ans):
  bad=choose_grade({'ultimate':(m['boss'],ult,'the ultimate must fit '+m['boss']+' and '+m['scenery']),'phases':(m['boss'],[expect],'bosses on maps 4-10 have 3 phases, bosses on maps 1-3 have 2')},'Trùm')(ans)
  if ans.get('second') not in ['60','50','40']:bad.append(('second phải là 60, 50 hoặc 40','second must leave the boss enough health for its later phases: choose 60, 50 or 40.'))
  return bad
 jobs.append(('B12','boss',f'm{n:02d}-boss',brief+art+f' Design the boss ultimate. This boss is on map {n}. Bosses on maps 4-10 have 3 phases, bosses on maps 1-3 have 2. Choose ultimate effect, phase count and the HP percent where phase two starts.',dict(ultimate=pool,phases=phases,second=['70','60','50','40','30']),boss_grade,None,80))
 icons=['chest','coin','anvil','bell','skull','leaf']
 keyed=dict(chest=('chest storage',['chest'],'storing items'),market=('market',['coin'],'buying and selling'),smith=('smith',['anvil'],'forging weapons'))
 jobs.append(('H10','service',f'm{n:02d}-signs',brief+' Choose the sign icon above each service in the safe camp: chest storage, market, smith.',dict(chest=icons,market=icons,smith=icons),choose_grade(keyed,'Biển hiệu'),None,50))
 return jobs

# ---------------------------------------------------------------- translation (after the English pack passes)
def glossary(m):
 """Fixed Vietnamese names from the design doc, so the translator keeps names consistent."""
 v=m['vi'];g={m['name']:v['name'],m['boss']:v['boss'],m['boss_short']:v['boss'].split(',')[0].strip(),m['lead'].removeprefix('the ').strip():v['lead']}
 if m['next']:g[m['next']]=next(x['vi']['name'] for x in spec_cache['maps'] if x['name']==m['next'])
 g.update({'Mist Gate':'Cổng Sương','Crow Band':'Đoàn Quạ','Avalon':'Avalon','Cai':'Cai','Elen':'Elen','Varro':'Varro'})
 for x,name in zip(m['monsters'],v['monsters']):g[x['name']]=name
 for x in spec_cache.get('maps',[]):g.setdefault(x['name'],x['vi']['name'])   # every place of the story keeps one name in all chapters
 return g
spec_cache={}
def needs(text,g):
 """Glossary names a line must carry: longest English term first, each span used once."""
 out=[];low=text.lower();used=[False]*len(text)
 for en in sorted(g,key=len,reverse=True):
  i=low.find(en.lower())
  if i>=0 and not any(used[i:i+len(en)]):
   for k in range(i,i+len(en)):used[k]=True
   out.append(g[en])
 return out
def translate(out,log,m):
 """D13 translates the player-facing English text into Vietnamese, in three parts."""
 sc=m['script'];g=glossary(m)
 parts={'talk':dict(l1=sc['lead'][0],l2=sc['lead'][1],l3=sc['lead'][2],v1=sc['folk'][0],v2=sc['folk'][1],v3=sc['folk'][2]),
  'tale':dict(legend=sc['legend'],q1=sc['quests'][0],q2=sc['quests'][1],q3=sc['quests'][2],q4=sc['quests'][3]),
  'skills':{'k%d'%i:x['skill'] for i,x in enumerate(m['monsters'],1)}}
 terms='\n'.join(f'{e} = {v}' for e,v in g.items())
 vi={}
 for part,src in parts.items():
  rules={f:(needs(t,g),max(6,int(len(t)*.4)),int(len(t)*1.6)+20) for f,t in src.items()}   # good Vietnamese is often shorter: a high floor made D13 pad its lines
  q=lambda fields,src=src:('Translate each English line of a fantasy game into natural Vietnamese with full diacritics. Keep the meaning and tone; do not add or drop facts. '
     'Use exactly these Vietnamese names for the English names:\n'+terms+'\nLines:\n'+json.dumps({f:src[f] for f in fields},ensure_ascii=False,indent=0))
  schema={f:{'type':'string','maxLength':hi+20} for f,(_,_,hi) in rules.items()}
  ans=work_item(out,log,'D13','translate',f"m{m['id']:02d}-vi-{part}",q(list(src)),schema,texts_grade(rules),'You are a professional English to Vietnamese game translator. Return JSON only.',1100,assist='D13' in HELPER or PROFILE_MODEL['D13']=='newcomer',focus=q)
  if not ans:return None
  vi.update(ans)
 return dict(name=g[m['name']],boss=g[m['boss']],lead=m['vi']['lead'],next=g.get(m['next'],''),lead_lines=dict(l1=vi['l1'],l2=vi['l2'],l3=vi['l3']),folk=dict(v1=vi['v1'],v2=vi['v2'],v3=vi['v3']),
  legend=vi['legend'],quests=dict(q1=vi['q1'],q2=vi['q2'],q3=vi['q3'],q4=vi['q4']),monsters=[dict(name=g[x['name']],skill=vi['k%d'%i]) for i,x in enumerate(m['monsters'],1)])

GAMEDEV={'G03':('monsterHP','map','Write function monsterHP(map) in JavaScript. map is an integer 1 to 10. Return Math.round(26 * Math.pow(1.35, map - 1)). Use Math.round and Math.pow only, no loops or variables.',lambda n:round(26*1.35**(n-1))),
 'S03':('bossHP','map','Write function bossHP(map) in JavaScript. map is an integer 1 to 10. Return Math.round(280 * Math.pow(1.4, map - 1)). Use Math.round and Math.pow only, no loops or variables.',lambda n:round(280*1.4**(n-1)))}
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
 q='Measured results for the story pack:\n'+'\n'.join(f'- {k}: '+('true' if v else 'FALSE') for k,v in checks.items())+'\nIf every value is true, verdict pass. If any value is FALSE, verdict fail.'
 expect='pass' if all(checks.values()) else 'fail'
 ans=work_item(out,log,pid,'review','review-'+'-'.join(sorted(checks)),q,dict(verdict=['pass','fail']),lambda x:[] if x.get('verdict')==expect else [('phiếu sai: kết quả đo là '+json.dumps(checks),f'verdict (vote): never answer "{x.get("verdict")}" again. Look for a false value: any false means fail, all true means pass.')],'Verify measured game test results. JSON only.',32)
 return ans and ans['verdict']
def triage(out,log,pid,failures):
 """Leads route each failure to the owner profile."""
 owners=sorted(PROFILE_MODEL)
 if not failures:failures=[dict(profile='N11',job='effects',key='fx',problem='effect does not match the skill')]
 items=failures[:4]
 q='Each problem must go back to the profile that made it.\n'+'\n'.join(f"t{i}: job {x['job']} key {x.get('key','')}: {x['problem'][:120]}" for i,x in enumerate(items,1))+'\nJob owners: mechanic key ending -a=G02, mechanic key ending -b=S02, status key ending -a=G01, status key ending -b=S01, effects=N11, scenery=G06, layout=G06, ambience=S06, boss=B12, service=H10, translate=D13, code key monsterHP=G03, code key bossHP=S03, review key with effects=G07, review key with boss=S07.'
 if pid=='M09':
  q='Choose the remedy for each problem by its number of attempts: 1 attempt = lesson, 2 attempts = retake, 3 or more attempts = assistant (a strong assistant helps the same profile).\n'+'\n'.join(f"t{i}: job {x['job']}, {x.get('tries',1)} attempt{'s' if x.get('tries',1)>1 else ''}" for i,x in enumerate(items,1))
  opts=['lesson','retake','assistant'];want={f't{i}':['lesson','retake','assistant'][min(2,x.get('tries',1)-1)] for i,x in enumerate(items,1)}
 else:
  opts=sorted(set(owners)-IDLE);want={f't{i}':x['profile'] for i,x in enumerate(items,1)}
 ans=work_item(out,log,pid,'triage','triage',q,{k:opts for k in want},lambda x:[(f'{k}: {x.get(k)} sai, đúng là {v}',f'{k} (problem {k[1:]}): never answer "{x.get(k)}" again. '+('Count its attempts: 1 = lesson, 2 = retake, 3 or more = assistant.' if pid=='M09' else 'Read its job and key, then look up that job in the owner list.')) for k,v in want.items() if x.get(k)!=v],'You are the team lead. Route problems correctly. JSON only.',80)
 return ans

# ---------------------------------------------------------------- the run
def work(out,n):
 try:return work_map(out,n)
 finally:release()
def work_map(out,n):
 out=Path(out)
 for d in ('run','checks','traces'):(out/d).mkdir(parents=True,exist_ok=True)
 s=spec();spec_cache.update(s);m=s['maps'][n-1];log=[]
 answers={}
 for pid,job,key,prompt,fields,grade,system,limit in jobs_for(s,n):
  answers[key.split('-',1)[1]]=work_item(out,log,pid,job,key,prompt,fields,grade,system or 'Choose values only from the schema. Answer in English. JSON only.',limit)
 code={pid:code_job(out,log,pid) for pid in GAMEDEV}
 pack=assemble(s,n,answers,code,log)
 checks=measure(pack)
 votes={pid:review(out,log,pid,{k:v for k,v in checks.items() if (k in ('monsters','mechanics','effects','stats')) == (pid=='G07')}) for pid in ('G07','S07')}
 failures=[dict(profile=r['profile'],job=r['job'],key=r['key'],problem='; '.join(h['problems'][0] for h in r['history'] if h['problems'])[:200] or 'đạt',tries=len(r['steps'])) for r in log if len(r['steps'])>1]
 leads={pid:triage(out,log,pid,failures) for pid in ('T08','M09')}
 pack['votes']=votes;pack['checks']=checks
 # the translator starts only when the English pack is complete and QA passed it
 english_ok=all(r['passed'] for r in log) and all(checks.values()) and all(v=='pass' for v in votes.values())
 if english_ok:
  ensure_translator()
  pack['vi']=translate(out,log,m)
 put(out/'run'/('map%02d.json'%n),pack)
 gate=evidence19(out,n,log,english_ok)
 return pack,gate,log

def assemble(s,n,ans,code,log):
 m=s['maps'][n-1];mons=[]
 for x in m['monsters']:
  mons.append(dict(id=x['id'],name=x['name'],skill=x['skill']))
 def pick(job,i,f):
  key=f'm{n:02d}-{job}'+('-'+'ab'[i] if job in ('mech','status','fx') else '')
  rows=[r for r in log if r['key']==key]
  if not rows or not rows[0]['passed']:return None
  return rows[0]['history'][-1]['answer'].get(f)
 for i,x in enumerate(mons):
  part=0 if i<5 else 1
  x['mechanic']=pick('mech',part,'m%d'%(i%5+1));x['status']=pick('status',part,'s%d'%(i%5+1));x['fx']=pick('fx',part,'f%d'%(i+1))
 g=lambda job:next((r['history'][-1]['answer'] for r in log if r['key']==f'm{n:02d}-{job}' and r['passed']),None)
 hp=fn_value(code.get('G03'),'monsterHP',n);boss_hp=fn_value(code.get('S03'),'bossHP',n)
 d=m['difficulty']
 return dict(format='avalon-story-pack-19',map=n,name=m['name'],scenery=m['scenery'],boss=m['boss'],lead=m['lead'],next=m['next'],
  stats=dict(level=d['level'],hp=hp,damage=d['damage'],speed=d['speed'],bossHP=boss_hp,cooldown=d['cooldown']),
  monsters=mons,props=[(g('props') or {}).get('p%d'%i) for i in range(1,7)] if g('props') else None,ambience=g('ambience'),
  bossDesign=g('boss'),signs=g('signs'),lang='en',
  layout={'s%d'%b:g('layout')['s%d'%b] for b in range(2,10)} if g('layout') else None,
  density={'s%d'%b:g('layout')['d%d'%b] for b in range(2,10)} if g('layout') else None,
  lead_lines=dict(zip(('l1','l2','l3'),m['script']['lead'])),folk=dict(zip(('v1','v2','v3'),m['script']['folk'])),legend=m['script']['legend'],quests=dict(zip(('q1','q2','q3','q4'),m['script']['quests'])),
  authors={**{r['key']:dict(profile=r['profile'],model=r['by'],steps=r['steps']) for r in log},'script':dict(profile='Claude',model='kịch bản đã chốt',steps=[])})
def fn_value(js,name,n):
 if not js:return None
 node=Path(os.environ.get('DOI7_NODE') or shutil.which('node')).absolute()
 r=subprocess.run([str(node),'--permission','--allow-fs-read='+str(ROOT),'--disable-proto=throw',str(ROOT/'story19'/'inspector19.cjs')],cwd=ROOT,input=json.dumps(dict(name=name,arg='map',js=js,want=[0]*10)).encode(),timeout=15,capture_output=True,check=True)
 vals=json.loads(r.stdout).get('values') or []
 return vals[n-1] if len(vals)==10 else None
def measure(p):
 mons=p['monsters']
 return dict(monsters=len(mons)==10,mechanics=all(x.get('mechanic') for x in mons),effects=all(x.get('fx') for x in mons),stats=p['stats']['hp'] is not None and p['stats']['bossHP'] is not None,
  scenery=bool(p['props']) and bool(p['ambience']) and bool(p.get('layout')),boss=bool(p['bossDesign']),signs=bool(p['signs']))

def evidence19(out,n,log,english_ok=False):
 problems=[];seen={};vi_problems=[]
 for r in log:
  if not r['passed']:(vi_problems if r['profile']=='D13' else problems).append('chưa đạt '+r['key']+' ('+r['profile']+')')
 for f in (out/'traces').glob('*.json'):
  z=get(f);role=z.get('role','')
  if trace_ready(f,role,z.get('key','')):seen.setdefault(role.split('-')[0].upper(),0);seen[role.split('-')[0].upper()]+=1
  else:problems.append('vết hỏng '+f.name)
 missing=sorted(set(PROFILE_MODEL)-IDLE-{'D13'}-set(seen))
 if missing:problems.append('chưa làm việc: '+', '.join(missing))
 assisted=sorted({r['profile']+'+'+'trợ lý' for r in log if r['passed'] and r['steps'][-1].startswith('assist')})
 translated='D13' in seen and not vi_problems and english_ok
 receipt=dict(map=n,language='en',release='allow' if not problems else 'hold',profiles=len(seen),expected_profiles=len(set(PROFILE_MODEL)-IDLE),traces=sum(seen.values()),assisted=assisted,problems=problems,
  vietnamese='done' if translated else ('failed' if english_ok else 'waiting for English'),vietnamese_problems=vi_problems)
 put(out/'checks'/'Nghiem-thu-cot-truyen.json',receipt)
 if receipt['release']=='allow':
  put(PACKS/('map%02d.json'%n),get(out/'run'/('map%02d.json'%n)))
  release()   # hand the graphics memory to the picture stage
  with AV_LOCK:receipt['pictures']=av_crew(out,n)
  put(out/'checks'/'Nghiem-thu-cot-truyen.json',receipt)
 return receipt

AV_LOCK=threading.Lock()   # maps run side by side but share one painter and one atlas
def av_crew(out,n):
 """The painter (P20) draws the accepted chapter: its ten backgrounds and its objects; the composer (P22) writes its music
 (pairs/roster/av-crew.json).
 Pictures never hold a map back: without them the game draws the Kenney tiles."""
 painter=ROOT/'story19'/'painter19.py';py=os.environ.get('DOI7_PY') or __import__('sys').executable
 def run(*args,limit=3600,tool=painter):
  try:
   r=subprocess.run([py,str(tool),*args],cwd=tool.parent,capture_output=True,text=True,timeout=limit)
   return r.returncode,(r.stdout or '')[-1500:]+(r.stderr or '')[-500:]
  except (OSError,subprocess.TimeoutExpired) as e:return 1,str(e)
 up,txt=run('--check',limit=30)
 if up:
  res=dict(painter='P20',state='waiting: painter server is not running',detail=txt[-200:])
 else:
  b,bt=run('bg','%d-%d'%(n*10-9,n*10));o,ot=run('art',str(n));v,vt=run('anim',str(n),tool=ROOT/'story19'/'animator19.py',limit=7200);c,ct=run('music',str(n),tool=ROOT/'story19'/'composer19.py')
  run('free',limit=90)   # the next chapter's language models need the card
  res=dict(painter='P20',composer='P22',animator='P21',state='done' if not (b or o or v or c) else 'problems',backgrounds=bt.strip().splitlines()[-1:],objects=ot.strip().splitlines()[-2:],motion=vt.strip().splitlines()[-2:],music=ct.strip().splitlines()[-1:])
 put(out/'checks'/'Hinh-anh-cot-truyen.json',res)
 return res['state']

def vi_slot(vi,f):
 """Where a translated line lives in the pack: (container, key)."""
 if f=='legend':return vi,'legend'
 if f[0]=='k':return vi['monsters'][int(f[1:])-1],'skill'
 return vi[{'l':'lead_lines','v':'folk','q':'quests'}[f[0]]],f
def revise_pack(out,n,notes):
 """The editor (the manager) read the Vietnamese and noted what is wrong, line by line (story19/notes_vi.json).
 D13 rewrites only those lines; every other line stays as it is. A line that fails keeps its old text."""
 out=Path(out);f=PACKS/('map%02d.json'%n)
 for d in ('run','checks','traces'):(out/d).mkdir(parents=True,exist_ok=True)
 pack=get(f) if f.is_file() else {}
 if not pack.get('vi'):return dict(map=n,state='no Vietnamese to revise')
 s=spec();spec_cache.update(s);m=s['maps'][n-1];sc=m['script'];g=glossary(m);log=[];vi=pack['vi'];done=[]
 put(out/'run'/f.name,json.loads(json.dumps(pack)))   # the pack as it was
 src=dict(l1=sc['lead'][0],l2=sc['lead'][1],l3=sc['lead'][2],v1=sc['folk'][0],v2=sc['folk'][1],v3=sc['folk'][2],legend=sc['legend'],
  q1=sc['quests'][0],q2=sc['quests'][1],q3=sc['quests'][2],q4=sc['quests'][3],**{'k%d'%i:x['skill'] for i,x in enumerate(m['monsters'],1)})
 try:
  ensure_assistant()   # registers every model D13 may hold, the newcomer included
  for fld,note in notes.items():
   box,key=vi_slot(vi,fld);old=box[key];t=src[fld];need=needs(t,g);rules={fld:(need,max(6,int(len(t)*.35)),int(len(t)*1.6)+20)};base=texts_grade(rules)
   grade=lambda x,base=base,fld=fld,old=old:base(x) or ([('chưa sửa',f'{fld} is the same as the rejected text; rewrite it as the editor asks.')] if x[fld].strip()==old.strip() else [])
   q=('An editor read this line of a fantasy game and wants it rewritten in natural Vietnamese with full diacritics.\nEnglish: '+t+'\nCurrent Vietnamese: '+old+'\nEditor note: '+note+
    ('\nUse exactly these names: '+', '.join(need) if need else '')+f'\nFix what the note says, keep the rest of the meaning, and return only the new line as {fld}.')
   ans=work_item(out,log,'D13','translate',f'm{n:02d}-fix-{fld}',q,{fld:{'type':'string','maxLength':rules[fld][2]+20}},grade,'You are a professional English to Vietnamese game translator. Return JSON only.',500,assist=False)
   if ans:box[key]=ans[fld];done.append(fld)
 finally:release()
 vi.update(name=g[m['name']],boss=g[m['boss']],lead=m['vi']['lead'],next=g.get(m['next'],''))
 for x,row in zip(m['monsters'],vi['monsters']):row['name']=g[x['name']]
 put(f,pack)
 return dict(map=n,state='done' if len(done)==len(notes) else 'part',fixed=done,left=[k for k in notes if k not in done])

def translate_pack(out,n,redo=False):
 """D13 alone: translate an accepted chapter that has no Vietnamese yet. The accepted English pack is only added to,
 and only when every line passed; otherwise it stays exactly as it was."""
 out=Path(out);f=PACKS/('map%02d.json'%n)
 for d in ('run','checks','traces'):(out/d).mkdir(parents=True,exist_ok=True)
 if not f.is_file():return dict(map=n,state='no accepted pack')
 pack=get(f)
 if (pack.get('vi') and not redo) or pack.get('lang')!='en':return dict(map=n,state='already Vietnamese')
 s=spec();spec_cache.update(s);m=s['maps'][n-1];log=[]
 if pack.get('name')!=m['name'] or pack.get('legend')!=m['script']['legend']:return dict(map=n,state='the pack is not the current script')
 put(out/'run'/f.name,pack)   # the pack as it was
 try:
  ensure_assistant();vi=translate(out,log,m)
 finally:release()
 if vi:
  pack['vi']=vi;put(f,pack)
 return dict(map=n,state='done' if vi else 'failed',jobs=[dict(key=r['key'],passed=r['passed'],steps=r['steps'],problems=r['history'][-1]['problems'][:4]) for r in log])

def map_list(choice):
 """'3-10' or '3,5,7' -> [3,...]; maps 1-10 only."""
 out=[]
 for part in str(choice).split(','):
  lo,_,hi=part.strip().partition('-')
  out+=range(int(lo),int(hi or lo)+1)
 if not out or any(not 1<=n<=10 for n in out):raise ValueError('Map 1-10')
 return sorted(set(out))
def next_map(choice=None):
 if choice:
  n=int(choice)
  if not 1<=n<=10:raise ValueError('Map 1-10')
  return n
 done={int(p.stem[3:]) for p in PACKS.glob('map*.json')}
 return next((n for n in range(1,11) if n not in done),10)
