'use strict';
// Avalon 17 acceptance tests. Fixtures isolate edge cases; pilot() only sends legal input.
// Requires the same game module built into the offline HTML, never a stub.
const assert=require('node:assert/strict');
const {validateWorld,DEFAULT,enter,record,fresh,checkSave,tick,advance,reborn,revive,harm,damage,dist,ends,inventory,equip,upgrade,forge,special,patterns,relicId,grab,poseFrame,mobInfo,chooseSkill}=require('./checks/base.cjs');
const world=validateWorld(DEFAULT);
const {progression,compareItem,unequip,lootKinds,lootDrops}=require('./checks/base.cjs');
const N=132, MAPS=100, FAMILIES=12, VARIANTS=11, SECOND=1000;
const levels=['easy','normal','hard'];
const detail={checks:0,mapLayouts:0,boundarySlots:0,bosses:0,chapters:0,spells:[],poseFrames:0,runs:[]};
const clone=v=>JSON.parse(JSON.stringify(v));
function ok(cond,why){detail.checks++;assert(cond,why)}
function rejected(f,why){let raised=false;try{f()}catch{raised=true}ok(raised,why)}
function finitePose(p){return p&&Object.keys(p.angle).length>=2&&Object.values(p.angle).every(Number.isFinite)&&Number.isFinite(p.drop)&&Number.isFinite(p.dive)}
function validPoint(m,e){return Number.isFinite(m.x)&&Number.isFinite(m.y)&&m.x>=0&&m.y>=0&&m.x<=e.bounds.w&&m.y<=e.bounds.h}
function badInput(){
 for(const edit of [w=>w.design.G06Rig.bound='bad',w=>delete w.design.S06Rig,w=>w.maps.pop(),w=>w.maps[2].units.pop(),w=>w.maps[0].units[2].respawnMs=3,w=>w.maps[0].boss={},w=>w.maps[49].boss.hp=1,w=>w.plan.S02.six='x']){
  let w=clone(world);edit(w);rejected(()=>validateWorld(w),'malformed world accepted')
 }
 const s=fresh(),e=enter(world,s,1,1700000000000);
 ok(checkSave(s),'initial save');
 ok(e.hero.level===1&&s.kit.rank.every(v=>v===1)&&progression(s).points===0,'starting levels');
 ok(!upgrade(e,0)&&!upgrade(e,1,5)&&!forge(e,3)&&!compareItem(e,4),'unearned upgrade');
 for(const edit of [q=>q.difficulty='legendary',q=>q.edition=16,q=>q.at=2,q=>q.open=100,q=>q.history[1].dead.pop(),q=>q.history[1].seen.pop(),q=>q.history[1].dead[0]=1,q=>q.history[1].first=1,q=>q.history[1].first=133,q=>q.history[1].seen[100]=true,q=>q.history[1].won=true,q=>q.kit.slots=[10,1],q=>q.kit.rank[0]=3]){
  let q=clone(s);edit(q);ok(!checkSave(q),'malformed save accepted '+String(edit))
 }
 for(const rank of [0,1.5,51]){
  const q=clone(s);q.kit.rank[3]=rank;ok(!checkSave(q),'invalid rank '+rank)
 }
 rejected(()=>enter(world,s,2,2000),'locked travel');
 detail.saveSizeAtStart=JSON.stringify(s).length;
}
function worldFixtures(){
 let s=fresh(),t=1700000000000,e=enter(world,s,1,t),layouts=new Set(),ids=new Set(),moves=0;
 let prevHp=0,prevDamage=0,walkKinds=new Set(),roster=null,extraXP=0;
 for(let k=1;k<=MAPS;k++){
  let r=e.rec,bodies=e.mon.slice(),where=bodies.map(m=>({x:m.x,y:m.y})),specimens=new Set();
  ok(bodies.length===N&&bodies.every(m=>!m.boss&&m.hp>0),'132 living mobs at entry, map '+k);
  ok(r.dead.length===N&&r.seen.length===N&&r.first===0,'fresh roster '+k);
  ok(e.bounds.w>1152&&e.bounds.h>620,'arena scope '+k);
  layouts.add(JSON.stringify([where,e.blocks]));
  let ranged=0;
  for(let j=0;j<N;j++){
   let m=bodies[j],a=mobInfo(m.kind,m.variant);
   ok(m.i===j&&m.id===N*(k-1)+j&&!ids.has(m.id),'spawn identity '+k+'/'+j);
   ok(m.kind>=0&&m.kind<FAMILIES&&m.variant>=0&&m.variant<VARIANTS&&validPoint(m,e),'actor geometry '+k+'/'+j);
   ok(m.name===a.name&&m.ranged===a.ranged&&typeof m.ranged==='boolean','metadata mismatch '+k+'/'+j);
   ranged+=+m.ranged;specimens.add(m.kind+'-'+m.variant);ids.add(m.id)
  }
  ok(specimens.size===N&&ranged>0&&ranged<N,'missing class or duplicate specimen '+k);
  if(k===1)roster={families:FAMILIES,variants:VARIANTS,total:N,melee:N-ranged,ranged};
  let hp=bodies.reduce((v,m)=>v+m.max,0),hit=bodies.reduce((v,m)=>v+m.hit,0);
  ok(hp>prevHp&&hit>=prevDamage,'difficulty regression '+k+' HP '+hp+'/'+prevHp+' damage '+hit+'/'+prevDamage);
  prevHp=hp;prevDamage=hit;
  const moved=new Set();
  for(let j=0;j<32;j++){
   tick(e,40,{},t+=40);
   for(let m of bodies)if(!moved.has(m.id)&&dist(m,where[m.i])>.2)moved.add(m.id);
   if(j%8===7&&k===1)for(let m of bodies){
    let p=poseFrame(e,m);
    ok(finitePose(p),'invalid locomotion '+m.name);
    if(p.pose==='walk')walkKinds.add(m.kind)
   }
   if(k>1&&moved.size===N)break
  }
  ok(moved.size===N,'motion '+k+' '+moved.size+'/132; idle '+bodies.filter(m=>!moved.has(m.id)).map(m=>m.name).join(','));
  moves+=moved.size;
  ok(bodies.every(m=>validPoint(m,e)),'patrol outside bounds '+k);
  rejected(()=>advance(e,0,0,'dawn',t),'premature exit '+k);
  for(let i=0;i<N;i++){
   let m=bodies[i],time=t+i;
   harm(e,m,99999,time,true);
   ok(!reborn(m,time+299999)&&reborn(m,time+300000)&&reborn(m,time+300001),'respawn '+m.id);
   ok(!reborn({...m,boss:true},time+900000),'boss revival '+m.id);
   ok(r.seen[i]===true&&r.first===i+1&&r.dead[i]===time,'first clear credit '+m.id);
   if(i===N-2)ok(e.mode==='play'&&!e.boss&&!r.won,'premature map unlock '+k)
  }
  ok(checkSave(s),'save on kill '+k);
  if(k%10===0){
   let b=e.boss;detail.bosses++;
   ok(b&&b.id===k/10&&e.mode==='play'&&!r.won,'missing boss or chapter gate '+k);
   rejected(()=>advance(e,0,1,'dawn',t),'skip boss '+k);
   if(k>=80){
    let max=10-(k/10-8)*2;
    for(let n=0;n<max;n++)harm(e,b,1,t+N+n);
    ok(!b.plated,'armor before threshold '+k);
    harm(e,b,1,t+N+max);ok(b.plated,'armor missing '+k);
    harm(e,b,25,t+N+max+1,true);ok(!b.plated,'armor break '+k)
   }
   harm(e,b,999999,t+N+30,true);
   ok(!b.hp&&!reborn(b,t+900000),'boss death '+k);
   rejected(()=>advance(e,2,1,'dawn',t),'bad decision '+k);detail.chapters++
  }
  ok(e.mode==='reward'&&r.won&&checkSave(s),'reward state '+k);
  let bag=inventory(s),p=progression(s);
  extraXP+=lootDrops(s,k,r).orb;
  ok(r.xp===lootDrops(s,k,r).orb&&r.bonus.length===0,'unclaimed orb on clear '+k);
  ok(p.xp===k*N+30*Math.floor(k/10)+extraXP&&p.level===Math.min(50,1+Math.floor(p.xp/270)),'XP sum '+k);
  ok(p.level===e.hero.level&&p.points===Math.min(196,Math.floor(p.xp/68)),'hero and skill levels '+k);
  ok(bag.blue===k&&bag.pink===k&&bag.ids.length===Math.floor((k+9)/10)+Math.floor((k+5)/10),'loot count '+k);
  let q=clone(s),back=enter(world,q,k,t+299999);
  ok(back.mon.length===N&&back.mon.every(m=>m.hp===0),'early respawn after reload '+k);
  revive(back,t+300000);
  ok(back.mon.filter(m=>m.hp>0).length===1,'independent clocks '+k);
  revive(back,t+300000+N-1);
  ok(back.mon.filter(m=>m.hp>0).length===N,'respawn complete '+k);
  back.mode='play';
  for(let m of back.mon)harm(back,m,999999,t+301000,true);
  grab(back,true);
  ok(q.history[k].first===N&&JSON.stringify(inventory(q))===JSON.stringify(bag),'duplicate credit '+k);
  ok(progression(q).xp===p.xp&&progression(q).points===p.points&&!back.rec.bonus.length,'respawn XP exploit '+k);
  t+=5000;
  e=advance(e,k%20===0?0:1,0,'bells',t);
  ok(checkSave(s),'transition '+k)
 }
 ok(layouts.size===MAPS&&ids.size===N*MAPS&&moves===N*MAPS,'world totals');
 ok(s.ending==='bells'&&s.answers.length===10&&e.mode==='end','campaign gate');
 for(let id=0;id<20;id++){
  let snapshot=JSON.stringify(s),cmp=compareItem(e,id);
  ok(cmp?.canForge&&cmp.id===id&&JSON.stringify(s)===snapshot,'unsafe compare '+id);
  ok(equip(e,id)&&unequip(e,+(id>=10))&&equip(e,id),'equip and remove '+id);
  for(let n=0;n<3;n++)ok(forge(e,id),'forge '+id);ok(!forge(e,id),'overforge '+id)
 }
 const invalid=clone(s);invalid.kit.rank[1]=51;
 ok(!checkSave(invalid),'accepted rank 51 with available points');
 ok(progression(s).points===196&&progression(s).level===50,'max hero or budget unreachable');
 for(let i=0;i<4;i++){
  ok(upgrade(e,i)&&s.kit.rank[i]===2,'rank +1');
  for(let n=2;n<50;n+=5)ok(upgrade(e,i,5)&&s.kit.rank[i]===Math.min(50,n+5)&&progression(s).points>=0,'rank +5 '+i);
  ok(!upgrade(e,i)&&!upgrade(e,i,5)&&s.kit.rank[i]===50,'rank cap')
 }
 ok(checkSave(s)&&inventory(s).pink===0&&inventory(s).blue===0&&progression(s).points===0,'gear or progression budget');
 ok(checkSave(clone(s))&&JSON.stringify(progression(clone(s)))===JSON.stringify(progression(s)),'level save round-trip');
 detail.progression={...progression(s),ranks:s.kit.rank};
 for(let mask=0;mask<1024;mask++){
  const answers=Array.from({length:10},(_,i)=>(mask>>i)&1),n=answers.filter(x=>!x).length;
  ok(ends({answers}).length===(n>=4&&n<=6?3:2),'ending conditions')
 }
 detail.mapLayouts=layouts.size;detail.boundarySlots=ids.size;detail.moved=moves;
 detail.roster=roster;detail.walkKinds=[...walkKinds].sort((a,b)=>a-b);
 detail.saveSizeAtEnd=JSON.stringify(s).length;detail.endingCombinations=1024;
}
function inventoryAndDifficulty(){
 let t=1900000000000,e=enter(world,fresh(),1,t);
 for(let j=0;j<7;j++)harm(e,e.mon[j],99999,t,true);
 ok(e.rec.drops.length===3&&checkSave(e.s),'missing drop');
 let q=clone(e.s);q.history[1].drops.push(q.history[1].drops[0]);ok(!checkSave(q),'duplicate drop');
 for(let p of e.rec.drops.slice()){
  e=enter(world,clone(e.s),1,t);e.hero.x=p.x;e.hero.y=p.y;grab(e);
  ok(checkSave(e.s),'pickup persistence')
 }
 ok(e.rec.drops.length===0&&!upgrade(e,1)&&forge(e,0)&&!upgrade(e,1),'pickup accounting');
 damage(e,999999);ok(e.mode==='dead','death');
 let a=enter(world,clone(e.s),1,t+300000);ok(a.hero.hp===a.hero.max&&a.rec.first===7,'retry');
 for(let i=0;i<7;i++)harm(a,a.mon[i],99999,t+300100,true);
 ok(a.rec.first===7&&!a.rec.drops.length&&!inventory(a.s).blue&&!inventory(a.s).pink,'no second kill credit');
 detail.difficulty=levels.map(mode=>{
  let u=enter(world,fresh(mode),1,10000);
  ok(u.s.difficulty===mode&&checkSave(u.s),'difficulty save '+mode);
  return {mode,hp:u.mon.reduce((v,m)=>v+m.max,0),hit:u.mon.reduce((v,m)=>v+m.hit,0)}
 });
 for(let j=1;j<3;j++)ok(detail.difficulty[j].hit>detail.difficulty[j-1].hit,'damage scale '+levels[j])
}
function bonusDrops(){
 const rolls=MAPS*N;
 let orbs=0,herbs=0,both=0,neither=0;
 for(let k=1;k<=MAPS;k++)for(let i=0;i<N;i++){
  const a=lootKinds(k,i),orb=a.includes('orb'),herb=a.includes('herb');
  ok(a.length===Number(orb)+Number(herb)&&a.join()==lootKinds(k,i).join(),'invalid or unstable loot '+k+'/'+i);
  orbs+=+orb;herbs+=+herb;both+=+(orb&&herb);neither+=+(!orb&&!herb)
 }
 const orbGivenHerb=both/herbs,herbGivenOrb=both/orbs;
 const within=(n,den,p)=>Math.abs(n-p*den)<=5*Math.sqrt(den*p*(1-p));
 ok(within(orbs,rolls,.12)&&within(herbs,rolls,.05)&&within(both,rolls,.006),'loot rates');
 ok(within(both,herbs,.12)&&within(both,orbs,.05)&&within(neither,rolls,.88*.95),'conditional loot rates');
 // Solo drops on the opening map make it possible to measure the pickup
 // radius and actual effect without interference from nearby items.
 for(const kind of ['orb','herb']){
  const t=1700000000000,e=enter(world,fresh(),1,t);
  const m=e.mon.find(m=>lootKinds(1,m.i).join()===kind);
  ok(m,'missing fixture '+kind);
  m.x=e.hero.x+220;m.y=e.hero.y;
  harm(e,m,99999,t,true);
  ok(checkSave(e.s)&&e.rec.bonus.length===1&&e.rec.bonus[0].kind===kind&&e.rec.xp===0,'pending '+kind);
  for(let mutate of [r=>r.bonus.push({...r.bonus[0]}),r=>r.xp++,r=>r.bonus[0].id=132,r=>r.bonus[0].x=-1]){
   let q=clone(e.s);mutate(q.history[1]);ok(!checkSave(q),'invalid '+kind+' save')
  }
  let q=enter(world,clone(e.s),1,t+50),p=q.rec.bonus[0],h=q.hero;
  h.x=p.x-86;h.y=p.y;h.hp=10;grab(q);
  ok(q.rec.bonus.length===1&&h.hp===10&&progression(q.s).xp===1,'pickup too early '+kind);
  h.x+=1;grab(q);
  ok(!q.rec.bonus.length&&progression(q.s).xp===(kind==='orb'?2:1),'pickup XP '+kind);
  ok(h.hp===10+(kind==='herb'?Math.ceil(h.max*.04):0)&&q.fx.some(f=>f.pickup===kind),'pickup effect '+kind);
  const xp=progression(q.s).xp;
  q=enter(world,clone(q.s),1,t+300000);harm(q,q.mon[m.i],99999,t+300001,true);
  ok(q.rec.bonus.length===0&&progression(q.s).xp===xp&&checkSave(q.s),'respawn renewed '+kind)
 }
 detail.loot={rolls,orbs,herbs,both,neither,observedOrbRate:orbs/rolls,observedHerbRate:herbs/rolls,orbGivenHerb,herbGivenOrb}
}
function specials(){
 const names=new Set(),combos=new Set();let samples=0,worst=0,counters=0;
 for(let c=1;c<=10;c++)for(let n=0;n<2;n++)for(let stage=1;stage<=(c>=6?3:2);stage++){
  let s=fresh(),time=1900000000000;s.open=10*c;let r=record(s,s.open);
  r.first=N;r.seen.fill(true);r.taken=3;r.dead.fill(time);r.xp=lootDrops(s,s.open,r).orb;
  let e=enter(world,s,s.open,time),b=e.boss;
  b.casts=n;b.stage=stage;b.hp=stage===1?b.max:Math.floor((stage===2?.42:.22)*b.max);e.hero.ifr=99999;
  special(e,b);
  const {name,warn,duration,combo,comboStart,comboTime}=b.cast;
  let counter=null;
  ok(stage===1?!combo:combo&&comboStart>warn&&comboTime-comboStart>=500,'missing counter warning '+name);
  ok(name===patterns(e,c)[n][0]&&warn>300,'cast order '+c);
  names.add(name);let ready=0,peak=0,peakAt=0,impact=null;
  for(let ms=10;ms<duration+60;ms+=10){
   tick(e,10,{},time+ms);let p=poseFrame(e,b);detail.poseFrames++;
   ok(finitePose(p)&&validPoint(b,e),'boss pose '+c+'/'+name);
   if(p.pose===name){ready=Math.max(ready,p.anticipation);if(p.contact>peak){peak=p.contact;peakAt=ms}}
   if(!impact&&e.fx.some(f=>f.type==='impact'&&f.source===name))impact=ms;
   if(combo&&!counter&&e.fx.some(f=>f.type==='impact'&&f.source===combo))counter=ms;
  }
  ok(ready>.94&&peak>.94&&impact!==null,'cast did not complete '+name);
  if(stage>1){
   ok(counter!==null&&Math.abs(counter-comboTime)<=10,'counter timing '+name+' '+counter+' expected '+comboTime);
   combos.add(combo);counters++
  }
  worst=Math.max(worst,Math.abs(peakAt-impact));samples++
 }
 ok(names.size===20&&samples===50&&worst<=20,'boss timing '+[names.size,samples,worst]);
 ok(combos.size===10&&counters===30,'missing counters');
 detail.combos=[...combos];detail.comboTrials=counters;
 detail.spells=[...names];detail.castTrials=samples;detail.worstImpactLagMs=worst
}

// Isolated mob AI fixtures allow attack windup and release without another class interfering.
function rosterAbilities(){
 let names=new Set(),casts=new Set(),ranged=0,melee=0,distinct=new Set(),abilities=new Set();
 for(let i=0;i<N;i++){
  let t=1000000,e=enter(world,fresh(),1,t),m=e.mon[i],h=e.hero;
  ok(!names.has(m.name),'duplicate monster name '+m.name);names.add(m.name);
  ok(Array.isArray(m.skills)&&new Set(m.skills).size===3,'three different abilities '+m.name);
  e.blocks=[];e.mon=[m];h.ifr=30000;
  const order=[];
  for(let j=0;j<3;j++){
   m.seq=j;
   let key=chooseSkill(e,m);
   order.push(key);abilities.add(key)
  }
  ok(new Set(order).size===3,'skill cycle '+m.name+' '+order.join(' / '));
  distinct.add(order.join('/'));
  m.seq=0;m.cool=0;m.x=h.x+(m.ranged?188:45);m.y=h.y;
  let delivered=false,telegraph=false;
  for(let n=0;n<100;n++){
   tick(e,32,{},t+=32);
   if(m.wind>0)telegraph=true;
   if(m.seq>0){delivered=true;casts.add(m.skill);break}
  }
  ok(telegraph&&delivered,'no telegraph or strike '+m.name+' '+m.skill);
  if(m.ranged)ranged++;else melee++
 }
 ok(distinct.size===N,'duplicate skill sequences '+distinct.size+'/'+N);
 detail.roster={...detail.roster,activeMelee:melee,activeRanged:ranged,localizedNames:names.size,skillTypes:abilities.size,skillSequences:distinct.size,openingStyles:casts.size};
}
// The pilot is intentionally not omnipotent. It may die and must then retry under ordinary rules.
// It may never edit hp, timestamps in saves, cooldowns, equipment, positions or phase counters.
function command(e,turn){
 let h=e.hero,v=null,best=Infinity,n=0,live=0;
 for(let m of e.mon){
  if(!m.hp)continue;
  let dx=m.x-h.x,dy=m.y-h.y,d=dx*dx+dy*dy;
  if(d<204*204)n++;
  if(e.rec.seen[m.i]&&!m.boss)continue;
  if(d<best){v=m;best=d}
  live++
 }
 if(!v)throw Error('missing combat target on '+e.s.at+' with '+e.rec.first+' marked');
 let d=Math.sqrt(best),a=Math.atan2(v.y-h.y,v.x-h.x),near=d<84;
 if(near)a+=Math.PI*.57*turn;
 if(d>112){
  // Slide around obstacles instead of driving directly into their center.
  let ux=Math.cos(a),uy=Math.sin(a);
  for(let rock of e.blocks){
   let dx=rock.x-h.x,dy=rock.y-h.y,q=dx*ux+dy*uy;
   if(q>0&&q<Math.min(d,100)&&Math.abs(dx*uy-dy*ux)<h.r+rock.r+5){
    a+=Math.sign(dx*uy-dy*ux||turn)*1.05;break
   }
  }
 }
 const danger=e.zones.some(z=>z.t<150&&(z.angle!=null||dist(z,h)<z.r+25));
 let roll=h.roll<=0&&(d>240||danger||v.boss&&v.cast&&v.cast.t>v.cast.warn-105&&v.cast.t<v.cast.warn+45);
 return {x:Math.cos(a),y:Math.sin(a),auto:true,roll:!!roll,wave:n>=Math.min(3,live)||v.boss&&d<193,flask:h.hp<h.max*.54}
}
function pilot(difficulty,limit){
 const s=fresh(difficulty),start=1700000000000;let now=start,e=enter(world,s,1,now),frames=0,deadBy={},points=[],supers=new Set(),styles=new Set(),last=now;
 while(points.length<limit){
  if(e.mode==='dead'){
   deadBy[s.at]=(deadBy[s.at]||0)+1;
   if(deadBy[s.at]>15)throw Error('unable to clear '+difficulty+' map '+s.at+' after 15 retries; firsts '+e.rec.first);
   e=enter(world,s,s.at,now);continue
  }
  if(e.mode==='reward'){
   ok(e.rec.first===N&&e.rec.won&&checkSave(s),'pilot clear '+s.at);
   let id=relicId(s.at);if(id>=0)equip(e,id);
   let budget=progression(s).points;
   while(budget-->0){
    let id=s.kit.rank.indexOf(Math.min(...s.kit.rank));
    ok(upgrade(e,id)&&progression(s).points===budget,'natural level budget '+s.at)
   }
   for(let j of s.kit.slots)if(j>=0)forge(e,j);
   points.push([s.at,(now-last)/1000,Math.round(e.hero.hp)]);last=now;
   e=advance(e,Math.floor(s.at/10)%2,Math.floor(s.at/10)%3,'bells',now);
   ok(checkSave(clone(s)),'pilot save round-trip '+s.at);
   if(process.argv.includes('--progress')&&points.length%10===0)console.error('pilot',difficulty,points.length,'deaths',s.deaths);
   continue
  }
  let key=command(e,(s.deaths%2?1:-1));
  tick(e,50,key,now+=50);frames++;
  if(e.boss?.cast)supers.add(e.boss.cast.name);
  for(let m of e.mon)if(m.skill&&!m.boss)styles.add(m.skill);
  if(e.age>400000||frames>limit*24000)throw Error('stalled '+difficulty+' map '+s.at+' first '+e.rec.first+' position '+[e.hero.x,e.hero.y]);
 }
 ok(points.length===limit&&checkSave(s)&&(limit<MAPS||s.ending==='bells'),'pilot incomplete '+difficulty);
 const p=progression(s);
 if(limit===MAPS)ok(p.level===50&&s.kit.rank.every(x=>x===50)&&p.points===0,'max ranks via campaign');
 return {difficulty,completed:points.length,ending:s.ending,deaths:s.deaths,deadBy,frames,seconds:(now-start)/SECOND,supers:[...supers],mobSkills:styles.size,ranks:s.kit.rank,progression:p,points}
}
badInput();worldFixtures();inventoryAndDifficulty();bonusDrops();rosterAbilities();specials();
for(let d of levels)detail.runs.push(pilot(d,1));
if(process.argv.includes('--campaign'))detail.runs.push(pilot('normal',MAPS));
if(process.argv.includes('--hard'))detail.runs.push(pilot('hard',MAPS));
if(process.argv.includes('--easy'))detail.runs.push(pilot('easy',MAPS));
console.log(JSON.stringify(detail));
