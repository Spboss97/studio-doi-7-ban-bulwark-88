const rad=Math.PI/180;
const ease=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
const curve=(dt,up,down)=>dt<0?0:dt<up?ease(dt/up):1-ease((dt-up)/down);
function impact(e,z){
 let last=e.fx.at(-1);Object.assign(last,{type:'impact',royal:true,angle:z.angle,length:z.length,source:z.source,ttl:310,life:310})
}
// The local joint angles feed the same skeleton in the arena and the rehearsal room.
// Torso, head, upper arm, forearm, hand, free arm, wing and trailing fabric at wind-up and contact.
const posing={
 thorns:[[-8,22,-15,10,4,12,0,18],[15,-22,27,18,0,18,0,-15]],
 bound:[[-15,15,-18,-22,0,-31,0,-15],[18,-19,32,11,0,20,0,24]],
 tide:[[-12,-8,17,10,12,-36,0,22],[16,9,-26,-18,-24,21,0,-26]],
 souls:[[6,-22,-11,26,6,20,0,15],[-9,7,25,-19,24,-27,0,-16]],
 siege:[[-11,-7,24,22,0,8,0,6],[15,9,-27,-13,13,-9,0,-10]],
 quake:[[-12,-4,-28,-46,0,-13,0,10],[18,8,28,10,-6,19,0,-11]],
 venom:[[-16,27,-12,9,0,5,0,-17],[17,-18,18,-3,0,0,0,21]],
 coil:[[19,-23,-5,9,0,0,0,16],[-14,27,22,0,0,0,0,-18]],
 cross:[[-8,-10,34,-14,3,-15,0,10],[12,15,-12,4,-39,21,0,-15]],
 bells:[[7,-13,-25,12,10,21,0,-14],[-14,12,21,-9,37,-28,0,19]],
 crystal:[[-7,-9,11,-18,37,-19,0,-16],[14,11,-14,23,-34,31,0,17]],
 blizzard:[[14,-18,18,14,19,33,0,23],[-13,17,-33,-17,-16,-32,0,-24]],
 forge:[[-12,-5,13,18,10,13,0,6],[15,9,-46,-49,-106,-20,0,-18]],
 bolt:[[8,-14,14,-10,-6,-17,0,-9],[-10,16,-10,3,-12,21,0,17]],
 flight:[[-13,11,-32,-24,-11,-10,-29,20],[16,-9,25,17,31,-7,27,-18]],
 talons:[[11,-13,25,9,20,19,21,-10],[-16,11,-39,-19,-28,-16,-17,19]],
 breath:[[-11,-19,4,6,0,-10,-22,-17],[9,17,32,0,0,12,16,17]],
 meteor:[[7,31,7,-7,0,13,29,19],[-11,-15,16,7,0,-12,-31,-20]],
 throne:[[-11,-5,-19,-14,-18,16,0,24],[14,13,27,17,27,-18,0,-19]],
 eclipse:[[9,-12,25,17,25,-13,0,12],[-9,14,-38,-21,-36,14,0,-17]]
};
// Direction-specific motion profiles chosen by the visual crew are shared by
// the in-game rigs, the bestiary, and the contact tests.
const motionCrew=typeof TEAM17==='undefined'?{}:TEAM17;
const inkCrew=motionCrew.G06||{trail:'spirit',mark:'diamond',banner:'cloth'};
const paceCrew=motionCrew.S06||{stride:'35',flap:'22',windup:'15'};
const heroCrew=motionCrew.H10||{scarf:'amber',stance:'guard',follow:'long'};
const mobCrew=motionCrew.N11||{gait:'prowl',glow:'emerald',cast:'sweep'};
const royalCrew=motionCrew.B12||{regalia:'rune',poise:'tower',finish:'recoil'};
// Artist keyframes use degrees in actor-local space, positive to the front.
// Each action goes from neutral through anticipation, lift, strike and recovery
// to neutral. The recovery half is scaled to the actual attack duration.
const motionTimes=[0,.2,.5,1,1.25,1.5];
const noOffsets=[0,0,0],maxOffsets=[6,12,5];
function motionOffsets(crew,phase){
 if(!crew.keys||crew.keys.length!==4||!(phase>0&&phase<1.5))return noOffsets;
 let i=0;
 while(phase>motionTimes[i+1])i++;
 const a=crew.keys[i-1]||noOffsets,b=crew.keys[i]||noOffsets;
 const weight=ease((phase-motionTimes[i])/(motionTimes[i+1]-motionTimes[i]));
 return maxOffsets.map((r,n)=>clamp((Number(a[n])||0)*(1-weight)+(Number(b[n])||0)*weight,-r,r))
}
const monsterSilhouettes=[
 // lift, pitch, recoil, swing, jaw opening, free arm, tail, air attack height
 [ 3, 9,19,12,32,0,16,10], [ 2, 9,13,39, 3,21, 1, 1],
 [ 2, 6,12, 6, 0,29, 4, 0], [ 4,17,18,24, 0, 8,20,12],
 [ 1, 7,11,19, 0,26,13, 6], [ 8,21,13,15, 0, 4,14,13],
 [ 2,14,11,37, 6,16, 4, 3], [ 5,19,14,18,26,12, 5,10],
 [ 6,23,14,19, 0, 0,17,13], [ 5, 9,13,24, 0, 8,15, 6],
 [ 5,14,16,20, 0, 0,26,10], [ 3,12,14, 8,26,13, 6, 5]
];
function creaturePose(e,m){
 const k=m.kind,t=e.age,index=m.i||0,v=m.variant||0;
 const [lift,pitch,recoil,reach,mouth,guard,tail,up]=monsterSilhouettes[k];
 const stride=Math.max(1,+paceCrew.stride),speed=ease(m.strideWeight||0);
 const cycle=(m.footPhase||0)*Math.PI/(stride*[.65,.59,.58,.7,.5,.64,.67,.69,.56,.97,.7,.43][k]);
 const step=Math.sin(cycle)*speed,stance=Math.cos(cycle)*speed;
 const breath=Math.sin(t*.0037+index),flutter=Math.sin(t*(k===8?.024:.015)+index*.51),sway=Math.cos(t*.0053+index*.33);
 const hit=curve(t-(m.hurtAt??-1e5),42,202),death=m.hp===0?ease((t-(m.deathAge??t))/450):0;
 const skill=m.skill||'attack',phase=m.wind>0?clamp(1-m.wind/Math.max(1,m.delay||m.wind),0,1):0;
 const elapsed=t-(m.struck??-1e5);
 const anticip=ease(phase/.66)*(1-ease((phase-.66)/.34));
 let contact=phase>0?ease((phase-.66)/.34):elapsed>=0?1-ease(elapsed/355):0;
 const twin=skill==='twice'||skill==='double';
 if(twin)contact=Math.max(contact,curve(elapsed-127,104,180));
 if(m.dash>0)contact=1;
 const slash=['cleave','rend','talons','swoop','lance','scythe','feather'].includes(skill);
 const jump=['leap','rush','swoop','charge','blink','shade','trample','feather'].includes(skill);
 const casting=['mend','chill','curse','web','snare','fire','spiral','ember','venom','spit','sonic','mire','thorns','shade','wisp','geyser','flare','cocoon','rain'].includes(skill);
 const flight=(k===5||k===8),spirit=(k===3||k===10),four=(k===0||k===9);
 const gait=mobCrew.gait==='spring'?1.32:mobCrew.gait==='stomp'?.86:1;
 const sweep=casting&&mobCrew.cast==='sweep',liftCast=casting&&!sweep;
 const force=contact-anticip*.75;
 let lean=.7*breath+speed*2.6-hit*recoil*.52+force*pitch*(slash?1.18:.72)+death*30;
 let head=-breath*2+.7*hit*recoil-anticip*7+contact*5-lean*.44-13*death;
 let upper=step*6+(slash?reach*1.38:reach)*force;
 let fore=step*3+force*reach*.51,wrist=-step*3+force*reach*.46,arm2=-step*8-guard*force;
 let wing=flutter*(+paceCrew.flap)*(1+v*.008),wing2=-wing*.7;
 let drop=breath*1.1-lift*Math.abs(step)*gait+anticip*2-contact*up*.34+death*11;
 let dive=-hit*3+contact*(m.ranged?1.8:5)-anticip*2.1;
 let tailAngle=tail*sway*.43+force*9;
 if(k===1){ // Tower shield stays over the breast as the axe comes down.
  upper=step*5+force*31;fore=11*force;wrist=12*force;arm2=(skill==='shield'?-18:9)*force+step*3;
 }
 if(k===2){ // The two drawing hands separate as the archer nocks.
  arm2=anticip*29-contact*8;upper=step*3+anticip*2-contact*7;
  fore=step*3+force*6;wrist=anticip*7;lean+=anticip*6-contact*3
 }
 if(k===4){
  upper=step*4+force*(sweep?21:8);fore=7*force;wrist=(sweep?13:5)*force;arm2=-force*22;
  drop+=liftCast?2*anticip-5*contact:0;
 }
 if(k===6){upper=step*8-force*43;fore=force*16;wrist=force*(slash?53:34);arm2=13*force}
 if(k===7){drop+=3*anticip-2*contact;head-=12*anticip+6*contact}
 if(k===9){upper+=step*3.1;wing=3*breath+step*3;wing2=0;head+=step*3.2}
 if(four)drop-=1.7*Math.max(0,stance);
 if(flight){
  wing=wing*.94-anticip*15+contact*11;wing2=-wing*.88;
  drop=-11+lift*.41*Math.sin(t*.006+index)-flutter*1.8+contact*6-anticip*4;
  dive+=contact*5;lean+=flutter*3-anticip*8;head+=anticip*4
 }
 if(spirit){
  drop=-6+lift*breath+anticip*3-up*contact*.74;
  wing=7*sway+4*force;wing2=-wing*.76;
  upper=7*sway+(sweep?24:15)*force;fore=6*breath-7*force;head-=3*breath
 }
 if(k===11){wing=12*step+force*13;wing2=-wing;head+=6*breath}
 if(k===0)head-=10*anticip;
 if(mobCrew.gait==='prowl')lean+=speed*2.1;
 if(mobCrew.gait==='stomp')drop+=Math.pow(Math.abs(stance),5)*2;
 lean-=anticip*(+paceCrew.windup-12)*.43;
 let jaw=mouth*force*.66+breath*2;
 switch(skill){
  case 'howl':head-=23*contact;lean-=9*contact;jaw+=18*contact;break;
  case 'bulwark':arm2-=30*force;lean-=6*contact;drop+=4*contact;break;
  case 'rain':upper-=23*force;head-=12*force;lean-=5*contact;break;
  case 'shade':tailAngle+=19*force;dive+=8*contact;drop-=6*anticip;break;
  case 'wisp':upper-=14*force;arm2+=31*force;wrist+=8*force;break;
  case 'feather':wing-=13*force;wing2+=15*force;head+=10*force;break;
  case 'scythe':lean+=5*force;upper+=9*force;arm2-=19*force;break;
  case 'geyser':head-=15*force;drop-=5*contact;jaw+=9*contact;break;
  case 'hunger':head+=14*force;wing+=14*contact;wing2-=11*contact;break;
  case 'trample':head+=12*force;lean+=6*force;drop-=3*anticip;break;
  case 'flare':tailAngle+=22*force;wing+=21*force;wing2-=18*force;break;
  case 'cocoon':wing+=16*force;wing2-=16*force;head-=8*contact;break;
 }
 let shoulderRoot=0;
 const keyPhase=m.dash>0?1:m.wind>0?phase:elapsed>=0?1+elapsed/710:0;
 if(!death&&keyPhase>0&&keyPhase<1.5){
  const [body,shoulder,neck]=motionOffsets(mobCrew,keyPhase);
  lean+=body;head+=neck;upper+=shoulder*(k===2?.55:1);
  // Wing and foreleg roots carry the shoulder motion for nonhumanoids.
  if(flight||k===10||k===11){wing+=shoulder;wing2-=shoulder*.72}
  if(four||k===7)shoulderRoot=shoulder*.65
 }
 const strideAngle=(four?15:flight?12:18)*step*gait;
 const swing=Math.max(0,stance),swing2=Math.max(0,-stance);
 const feet=flight?contact*22:jump?anticip*10:0;
 const knee=(k===2||k===6||k===1)?19:17;
 const fall=m.hp===0;
 let pose=fall?'death':hit>.35?'hurt':(m.wind>0||contact>.02)?skill:speed>.01?'walk':'idle';
 return {pose,anticipation:anticip,contact,drop:drop-(m.lift||0),dive,
  angle:{body:lean,head,jaw,
   upper,fore,blade:wrist,arm2,wing,wing2,
   tip:-wing*.38+(flight?9:3)*Math.cos(t*.015+index),tip2:-wing2*.46,
   tail:tailAngle,cloth:-speed*7+6*sway-7*force,
   thigh:strideAngle+feet+shoulderRoot,shin:knee*swing-strideAngle*.21-3*force,
   thigh2:-strideAngle+feet,shin2:knee*swing2+strideAngle*.21-3*force,
   back:-strideAngle-feet,knee:-swing2*18,
   back2:strideAngle-feet,knee2:-swing*18}}
}
function poseFrame(e,m){
 if(m!==e.hero&&!m.boss)return creaturePose(e,m);
 let t=e.age,hero=m===e.hero,king=!!m.boss,art=e.world.design.G06Rig,tune=e.world.design.S06Rig;
 let speed=ease(m.strideWeight||0),gait=(m.footPhase||0)*Math.PI/(+tune.stride*(king?1.7:hero?1:.8)),walk=Math.sin(gait)*speed,breath=Math.sin(t*.0037+(m.i||0)),beat=Math.sin(t*.009+(m.i||0));
 let anticipation=0,contact=0,pose='idle',comboPose=null,dive=0,drop=0;
 let [torso,head,arm,elbow,wrist,off,wing,cape]=[breath*1.7-speed*3,-breath*2,walk*7,Math.abs(walk)*5,-walk*6,-walk*10,beat* +tune.wings*.52,breath*4-speed*tune.cloak*.55];
 if(hero){
  let k=t-(m.swingAt??-1e5),a=t-(m.chimeAt??-1e5),v=t-(m.evadeAt??-1e5),f=t-(m.healAt??-1e5),hurt=t-(m.hurtAt??-1e5);
  let lunge=curve(k,94,heroCrew.follow==="snap"?183:249),coil=curve(k,42,55),ring=curve(a,86,450),roll=curve(v,76,213),drink=curve(f,160,310),hit=curve(hurt,65,235);
  pose=roll>.2?'roll':ring>.1?'wave':drink>.2?'flask':lunge>.02?'slash':'idle';
  torso+=({guard:-3,fencer:2,forward:5}[heroCrew.stance]||0);wrist+=({guard:-9,fencer:18,forward:8}[heroCrew.stance]||0);
  torso+=17*lunge-12*coil-13*ring+26*roll-11*hit;head+=-8*lunge-9*drink+8*roll;
  arm+=-53*lunge+14*coil-38*ring+26*roll;
  elbow+=20*lunge-9*ring;wrist+=114*lunge-25*coil+41*ring;
  off-=44*ring+15*roll+16*lunge+54*drink;cape+=+tune.cloak*(1.4*lunge+1.7*roll-ring);
  drop=12*roll+4*lunge+3*hit;dive=lunge*7+roll*4;contact=lunge;
  const [age,attack,release]=roll>.2?[v,76,213]:ring>.1?[a,86,450]:drink>.2?[f,160,310]:[k,94,heroCrew.follow==='snap'?183:249];
  let [body,shoulder,neck]=motionOffsets(heroCrew,age<=attack?age/attack:1+(age-attack)/(2*release));
  torso+=body;head+=neck;arm+=shoulder
 }else if(king&&m.cast){
  let c=m.cast,u=c.t/c.warn,v=+tune.anticipation/100;
  pose=c.name;anticipation=ease(u/v)*(1-ease((u-v)/(1-v)));contact=ease((u-v)/(1-v))*(1-ease((c.t-c.warn)/(c.duration-c.warn)));
  if(c.counterTarget&&c.comboTime>c.comboStart){
   comboPose=c.combo;
   const progress=clamp((c.t-c.comboStart)/(c.comboTime-c.comboStart),0,1);
   anticipation=Math.max(anticipation,ease(progress/.7)*(1-ease((progress-.7)/.3)));
   contact=Math.max(contact,ease((progress-.7)/.3)*(1-ease((c.t-c.comboTime)/285)));
  }
  let [a,b]=posing[pose],r=a.map((j,i)=>j*anticipation+b[i]*contact);
  if(pose==='bound'){r[0]*=art.bound==='rear'?-1:1;drop=art.bound==='crouch'?13*anticipation:-5*anticipation}
  if(pose==='flight'&&art.flight==='fold')r[6]*=-1;
  if(pose==='breath')r[1]+=art.breath==='recoil'?Math.sin(c.t*.028)*7*contact:9*contact;
  if(pose==='coil'&&art.coil==='sway')r[0]+=Math.sin(c.t*.009)*8*(anticipation+contact);
  if(pose==='eclipse'&&art.eclipse==='overhead'){r[2]-=44*anticipation;r[4]+=39*contact}
  torso-=r[0]*tune.lean/16;head-=r[1];arm+=r[2];elbow+=r[3];wrist+=r[4];off+=r[5];wing+=r[6]*tune.wings/24;cape+=r[7]*tune.cloak/16;
  let [body,shoulder,neck]=motionOffsets(royalCrew,u<=1?u:1+(c.t-c.warn)/(2*(c.duration-c.warn)));
  // All royal source frames face left, opposite the hero and the mobs.
  torso-=body;head-=neck;arm-=shoulder;wing-=shoulder*.55;
  let follow=curve(c.t-c.warn,(c.duration-c.warn)*.53,(c.duration-c.warn)*.47);
  torso+=({lean:-2,lunge:-5,tower:3}[royalCrew.poise]||0)*anticipation+follow*(royalCrew.finish==='recoil'?5:-6);
  head+=follow*(royalCrew.finish==='bow'?-9:4);cape+=follow*6;
  dive=(royalCrew.poise==='lunge'?-6:-2)*contact;
  drop+=['forge','quake' ,'siege'].includes(pose)?12*contact:3*anticipation;dive-=6*contact
 }else{
  anticipation=m.wind>0?ease(1-m.wind/m.delay):0;contact=m.dash>0?1:curve(t-(m.struck??-1e5),50,350);
  let force=contact-anticipation,thrust=['charge','rush','leap','twice'].includes(m.skill),aim=['kite','double','fan','fire'].includes(m.skill);
  let direction=king?-1:1;
  pose=anticipation||contact?m.skill:'idle';torso+=direction*(thrust?15:9)*force;head+=7*force;
  arm+=(aim?11:26)*force;elbow-=14*force;wrist+=30*force;off-=17*force;wing-=force*tune.wings;cape+=force*tune.cloak;drop=4*anticipation;dive=direction*(thrust?5:2)*contact
 }
 if(king&&[2,4,6,8].includes(m.id))drop+=Math.sin(t*.004)*4-4;
 let lift=m.lift||0,air=clamp(lift/45,0,1);
 let ankle=(x)=>Math.max(0,x)*speed*24+air*20;
 let front=Math.cos(gait),stride=(king?10:15)*walk;
 return {pose:comboPose||pose,contact,anticipation,drop:drop-2.3*Math.abs(walk)-lift,dive,
  angle:{body:torso,head,lower:arm*.72,jaw:arm*.56,upper:arm,fore:elbow,blade:wrist,arm2:off,cloth:cape,wing,wing2:-wing*.69,tip:wing*.45,tip2:-wing*.38,tail:-cape+beat*5,
  thigh:stride-air*25,shin:ankle(front),foot:-ankle(front)*.7-stride*.48,thigh2:-stride+air*26,shin2:ankle(-front),foot2:-ankle(-front)*.7+stride*.48,back:-stride-air*12,back2:stride+air*13,knee:-ankle(-front)*.77,knee2:-ankle(front)*.77}}
}
