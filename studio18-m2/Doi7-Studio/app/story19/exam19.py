"""Staff exam: every candidate model sits the same first-try questions of a profile, and the job goes to the best one.
Run by boot.py --story with DOI7_EXAM=1. Nothing is learned or saved into the packs; the result is story19/roster.json."""
import json,sys,threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import staff19 as s
CANDIDATES=['qa','gamedev','assistant','newcomer']          # besides the model that holds the job today
SIZE=['literature','screenwriter','av','reader_a','reader_b','qa','gamedev','assistant','translator','newcomer']   # small to large: a tie goes to the lighter one
PROFILES=['G01','S01','G02','S02','N11','G06','S06','B12','H10','T08','M09','G07','S07','D13']
MARGIN=8        # percent points a newcomer must win by
def questions():
 """(profile, key, prompt, schema, system, limit, grade) for the ten maps, plus gate and routing cases."""
 sp=s.spec();s.spec_cache.update(sp);out=[]
 for n in range(1,11):
  for pid,job,key,prompt,fields,grade,system,limit in s.jobs_for(sp,n):
   out.append((pid,job,key,prompt,fields,grade,system or 'Choose values only from the schema. Answer in English. JSON only.',limit))
 names=dict(G07=('monsters','mechanics','effects','stats'),S07=('scenery','boss','words','signs'))
 grab=[]
 def catch(out_,log,pid,job,key,prompt,schema,grade,system,limit=160,assist=True,focus=None):
  grab.append((pid,job,key,prompt,schema,grade,system,limit));return None
 real=s.work_item;s.work_item=catch
 try:
  for pid,ks in names.items():
   for i in range(6):s.review(None,[],pid,{k:not(i%2 and j==(i+len(ks))%len(ks)) for j,k in enumerate(ks)});grab[-1]=grab[-1][:2]+(f'gate{i}',)+grab[-1][3:]
  mix=[('G01','status','a'),('S02','mechanic','b'),('N11','effects','a'),('G06','scenery',''),('S01','status','b'),('G02','mechanic','a'),('B12','boss',''),('G06','layout','')]
  short=dict(status='status',mechanic='mech',effects='fx',scenery='props',boss='boss',layout='layout')
  for i in range(6):
   fs=[dict(profile=p,job=j,key='m%02d-%s'%(i+3,short[j])+('-'+h if h else ''),problem='the answer does not fit the description',tries=1+(i+k)%4) for k,(p,j,h) in enumerate(mix[i:i+4] if i<5 else mix[:4])]
   for pid in ('T08','M09'):s.triage(None,[],pid,fs);grab[-1]=grab[-1][:2]+(f'route{i}',)+grab[-1][3:]
  for n in (3,4,5,10):   # the translator's paper: s.translate stops at the first part, so hand each part back as done
   def part(*x,**k):catch(*x,**k);return {f:'' for f in x[6]}
   s.work_item=part;s.translate(None,[],sp['maps'][n-1])
 finally:s.work_item=real
 return out+grab
def mark(schema,grade,ans):
 """Share of the fields that are right (0-1), and whether the whole answer passes."""
 if not isinstance(ans,dict):return 0,False
 bad=grade(ans)
 if not bad:return 1,True
 wrong=s.failed_fields(schema,bad)
 return max(0,1-len(bad if wrong is None else wrong)/len(schema)),False
def sit(out,model,qs):
 """One model answers every question it is a candidate for."""
 out=Path(out)/model;(out/'run').mkdir(parents=True,exist_ok=True);(out/'traces').mkdir(exist_ok=True);rows=[]
 try:
  for pid,job,key,prompt,schema,grade,system,limit in sorted(qs,key=lambda q:q[0]):
   ans,err=s.ask(out,pid,model,key,prompt+s.allowed(schema),schema,s.system_for(pid,system,job),limit)
   score,whole=mark(schema,grade,ans);rows.append(dict(pid=pid,model=model,key=key,score=score,whole=whole,answer=ans))
 finally:s.release()
 return rows
def choose(rows,holders):
 """Per profile: keep the holder unless a candidate is clearly better."""
 out={}
 for pid in PROFILES:
  table={}
  for m in {r['model'] for r in rows if r['pid']==pid}:
   mine=[r for r in rows if r['pid']==pid and r['model']==m]
   table[m]=dict(score=round(100*sum(r['score'] for r in mine)/len(mine)),whole=sum(r['whole'] for r in mine),of=len(mine))
  now=holders[pid]
  if len(table)<2:continue
  best=max(table,key=lambda m:(table[m]['score'],table[m]['whole'],-SIZE.index(m)))
  hire=best if table[best]['score']>=table[now]['score']+MARGIN else now
  new=table.get('newcomer');tie=new and hire!='newcomer' and abs(new['score']-table[hire]['score'])<MARGIN
  out[pid]=dict(before=now,after=hire,assistant='newcomer' if tie else None,table=table)   # SP Boss's rule: a newcomer that ties comes in as the assistant
 return out
def run(out,lanes=1):   # one candidate at a time: three together overflow a 12 GB card and run ten times slower
 s.ensure_assistant();holders=dict(s.PROFILE_MODEL);rows=[];here=[]
 for m in CANDIDATES:
  try:s.a.paths(m);here.append(m)
  except Exception as exc:print('THI vắng mặt',m,type(exc).__name__,str(exc)[:160],flush=True)
 qs=[q for q in questions() if q[0] in PROFILES]
 def sits(m,pid):return holders[pid]==m or (m=='newcomer' if pid=='D13' else m in here) and m in here
 work=[(m,[q for q in qs if sits(m,q[0])]) for m in dict.fromkeys(here+[holders[p] for p in PROFILES])]
 with ThreadPoolExecutor(lanes) as pool:
  for part in pool.map(lambda w:sit(out,*w),work):rows+=part
 result=choose(rows,holders)
 s.put(Path(out)/'exam.json',dict(result=result,rows=rows))
 old=s.roster()
 s.put(s.ROSTER,dict(jobs={**old.get('jobs',{}),**{p:r['after'] for p,r in result.items() if r['after']!=r['before']}},assistants={p:r['assistant'] for p,r in result.items() if r['assistant']}))
 for p,r in result.items():
  print('THI',p,r['before'],'->',r['after'],'tro-ly='+str(r['assistant'] or '-'),' '.join(f"{m}={t['score']}%({t['whole']}/{t['of']})" for m,t in sorted(r['table'].items(),key=lambda x:-x[1]['score'])),flush=True)
 return result
