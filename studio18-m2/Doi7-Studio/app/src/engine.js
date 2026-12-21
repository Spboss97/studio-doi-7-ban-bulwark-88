const W=1152,H=620,TAU=2*Math.PI,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const TYPES=[
 ['Lang xám','Lao thẳng khi thấy con mồi.',.93,1.37,15],
 ['Lính khiên','Chịu ít sát thương từ phía trước, trừ sóng chuông.',1.45,.81,20],
 ['Cung thủ gai','Giữ khoảng cách, ngắm trước khi bắn.',.88,.84,16],
 ['Hồn lạnh','Hút máu hoặc dịch chuyển sau lưng.',.81,1.17,15],
 ['Tu sĩ sương','Chữa đồng đội hoặc rải vùng nguyền.',1.08,.73,18],
 ['Quạ mỏ sắt','Vờn quanh rồi bổ xuống.',.79,1.45,15],
 ['Lính xương','Tấn công hai nhịp liên tiếp.',1.2,.92,17],
 ['Cóc đầm lầy','Phun đầm độc, chậm nhưng nguy hiểm.',1.32,.7,20],
 ['Dơi đỏ','Bám sườn và rút máu.',.72,1.54,14],
 ['Kỵ sĩ lưu đày','Phi nước đại dọc đường cảnh báo.',1.38,.98,21],
 ['Đốm lửa ma','Bắn cầu lửa ra nhiều hướng.',.76,.91,15],
 ['Nhện dệt đêm','Giăng tơ làm chậm bước chân.',.91,1.15,16]
];
const BOSSES=['Hươu Gác Mộ','Lão Lái Đò','Hiệp Sĩ Đá','Mãng Xà Hồ Sâu','Viện Trưởng Đỏ','Nữ Vương Sương','Thợ Rèn Sấm','Kỵ Sĩ Quạ','Rồng Tro','Vua Không Tên'];
const GIFTS=['Thương','Giáp','Chuông'];
// A map's twelve family templates expand to 11 companies of 12 independently
// identified actors. The count and the per-actor kill record are both persisted.
const MOB_COUNT=132;
const FIELD_W=W*3;
const FIELD_H=H*3;
const MODES=['easy','normal','hard'];
const VARIANTS=[
 ['Rừng Thẳm','Giữ địa bàn, di chuyển theo vòng tuần tra.'],
 ['Thiết Giáp','Giáp dày giảm đòn thường. Sóng chuông xuyên giáp.'],
 ['Băng Lam','Đòn trúng khiến bước chân nặng hơn.'],
 ['Tro Đỏ','Bùng lửa tại chỗ sau khi gục ngã.'],
 ['Dạ Tinh','Đánh vòng sườn thay vì đuổi thẳng.'],
 ['Hoàng Kim','Rút ngắn thời gian nghỉ giữa hai đòn.'],
 ['Huyết Nguyệt','Hút sinh lực mỗi lần gây sát thương.'],
 ['Gió Lốc','Di chuyển nhanh, truy đuổi xa hơn.'],
 ['Độc Nha','Rải độc tại vị trí đang nhắm đến.'],
 ['Sấm Tím','Gọi thêm một tia sét sau mỗi hai đòn.'],
 ['Vương Miện','Được giáp hộ mệnh hoặc lính hộ vệ khi giao chiến.']
];
const FAMILY_SKILLS=[
 ['rush','rend','leap'],['shield','charge','bash'],['double','kite','pierce'],
 ['blink','drain','chill'],['mend','curse','thorns'],['swoop','rush','talons'],
 ['twice','bash','cleave'],['venom','spit','mire'],['drain','leap','sonic'],
 ['charge','lance','cleave'],['fire','spiral','ember'],['web','venom','snare']
];
const ELITE_SKILLS=['howl','bulwark','rain','shade','wisp','feather','scythe','geyser','hunger','trample','flare','cocoon'];
const SKILL_TITLES={
 howl:'Tiếng hú bầy đàn',bulwark:'Thành lũy',rain:'Mưa tên',shade:'Phân bóng',wisp:'Đèn dẫn hồn',
 feather:'Mưa lông vũ',scythe:'Lưỡi hái',geyser:'Suối độc',hunger:'Cơn khát',trample:'Giày xéo',flare:'Bùng cháy',cocoon:'Kén tơ',
 rush:'Vồ mồi',rend:'Cắn xé',leap:'Nhảy chồm',shield:'Đập khiên',charge:'Húc thẳng',bash:'Phá thế',
 double:'Song tiễn',fan:'Quạt tên',kite:'Lùi bắn',pierce:'Tên xuyên giáp',blink:'Bước ma',drain:'Hút máu',
 chill:'Hơi lạnh',mend:'Chữa lành',curse:'Lời nguyền',thorns:'Gai nhọn',swoop:'Bổ nhào',talons:'Vuốt chéo',
 twice:'Chém đôi',cleave:'Chém ngang',venom:'Dịch độc',spit:'Phun axít',mire:'Đầm lầy',sonic:'Siêu âm',
 lance:'Đâm thương',fire:'Hỏa cầu',spiral:'Lửa xoáy',ember:'Than hồng',web:'Tơ độc',snare:'Bẫy tơ'
};
function mobInfo(kind,variant){
 let ids=FAMILY_SKILLS[kind].slice(),a=TEAM17.G02||{},b=TEAM17.S02||{};
 if(kind===0&&a.wolf==='bite')ids=['rend','leap','rush'];
 if(kind===2&&a.archer==='fan')ids[0]='fan';
 if(kind===4&&b.mage==='curse')ids=['curse','thorns','mend'];
 if(kind===9&&a.knight==='cleave')ids=['cleave','charge','lance'];
 // Six different permutations in the first six companies. Five elite
 // companies insert one family-specific skill and change its position.
 if(variant>=6)ids[1]=ELITE_SKILLS[kind];
 if(variant%2)ids.reverse();
 ids.push(...ids.splice(0,Math.floor(variant/2)%3));
 return {name:TYPES[kind][0]+' · '+VARIANTS[variant][0],trait:VARIANTS[variant][1],
  ranged:[2,4,7,10,11].includes(kind),ids,skills:ids.map(k=>SKILL_TITLES[k])}
}
function expandMap(m){
 if(m.units.length===MOB_COUNT)return m;
 return {...m,units:Array.from({length:MOB_COUNT},(_,j)=>({
   id:(m.id-1)*MOB_COUNT+j,kind:m.units[j%12].kind,variant:formationRole(j),
   rank:m.chapter,respawnMs:300000
  }))}
}
function difficultyHP(mode){
 return mode==='easy'?.78:mode==='hard'?Number(TEAM17.S01?.hardHP||120)/100:1
}
function validateWorld(w){
 if(w?.format==='avalon-15')w={...w,format:'avalon-16',design:DEFAULT.design};
 if(!w||!['avalon-16','avalon-17'].includes(w.format)||!Array.isArray(w.maps)||w.maps.length!==100)throw Error('Cần đủ 100 bản đồ.');
 for(let [k,v] of Object.entries(ALLOWED)){
  let row=w.design?.[k];
  if(!row||Object.keys(row).length!==Object.keys(v).length||Object.entries(v).some(([f,a])=>!a.includes(row[f])))throw Error('Sai thiết kế '+k)
 }
 for(let [k,v] of Object.entries(LEGACY)){
  let row=w.plan?.[k];
  if(!row||Object.keys(row).length!==Object.keys(v).length||Object.entries(v).some(([f,a])=>!a.includes(row[f])))throw Error('Sai hồ sơ '+k)
 }
 const t=w.plan.S01;
 w.maps.forEach((m,i)=>{
  let c=Math.floor(i/10)+1,b=m.boss;
  if(m.id!==i+1||m.chapter!==c||m.beat!==i%10+1||m.seed!==((i+1)*7919+1501)%104729||m.hp!==Math.floor(+t.hp+i*(+t.step))||!Number.isFinite(m.damage)||Math.abs(m.damage-(+t.hit+i*.21))>.001||m.speed!==42+i*.35||!Array.isArray(m.units)||m.units.length!==(w.format==='avalon-17'?MOB_COUNT:12)||!!b!==(i%10===9))throw Error('Thông số bản đồ '+(i+1)+' không hợp lệ.');
  if(b&&(b.id!==c||b.hp!==+t.boss+190*(c-1)+14*(c-1)**2||b.damage!==12+3*c||b.phases!==(c>=6?3:2)||b.respawn!==false||b.endsChapter!==true))throw Error('Sai trùm '+c);
  m.units.forEach((u,j)=>{if(u.id!==m.units.length*i+j||(w.format==='avalon-17'&&u.variant!==formationRole(j))||u.kind!==(j*5+(i+1)*7+c)%12||u.rank!==c||u.respawnMs!==300000)throw Error('Sai mốc hồi sinh hoặc vị trí.')})
 });
 return {...w,format:'avalon-17',maps:w.maps.map(expandMap)};
}
function fresh(difficulty='normal'){
 if(!MODES.includes(difficulty))throw Error('Độ khó không hợp lệ');
 return {edition:17,difficulty,kit:newKit(),at:1,open:1,history:{},answers:[],gifts:[0,0,0],ending:'',deaths:0}
}
function record(s,k){return s.history[k]??={first:0,xp:0,bonus:[],drops:[],taken:0,seen:Array(MOB_COUNT).fill(false),dead:Array(MOB_COUNT).fill(null),won:false}}
function count(n){return n}
function checkSave(s,world=DEFAULT){
 const valid=(x,l,h)=>Number.isSafeInteger(x)&&x>=l&&x<=h;
 if(!s||s.edition!==17||!MODES.includes(s.difficulty)||Array.isArray(s.history)||!valid(s.open,1,100)||!valid(s.at,1,s.open)||!valid(s.deaths,0,1e9)||!s.history||typeof s.history!=='object'||!Array.isArray(s.answers)||s.answers.length>10||s.answers.some(v=>![0,1].includes(v))||!Array.isArray(s.gifts)||s.gifts.length!==3||s.gifts.some(v=>!valid(v,0,10))||!['','dawn','throne','bells'].includes(s.ending))return false;
 if(s.gifts.reduce((a,b)=>a+b)!==s.answers.length||s.answers.length!==Math.floor((s.open-1)/10)+(s.ending?1:0))return false;
 if(s.ending&&(s.open!==100||!s.history[100]?.won||!ends(s).includes(s.ending)))return false;
 if(Object.keys(s.history).length!==s.open)return false;
 for(let k=1;k<=s.open;k++){
  let r=s.history[k];
  if(!r||typeof r.won!=='boolean'||!valid(r.first,0,MOB_COUNT)||r.won&&r.first!==MOB_COUNT||k<s.open&&!r.won||!Array.isArray(r.dead)||r.dead.length!==MOB_COUNT||!Array.isArray(r.seen)||r.seen.length!==MOB_COUNT)return false;
  let seals=0;
  for(let i=0;i<MOB_COUNT;i++){
   let t=r.dead[i];
   if(typeof r.seen[i]!=='boolean'||(t!==null&&(!r.seen[i]||!valid(t,0,8640000000000000))))return false;
   if(r.seen[i])seals++
  }
  if(seals!==r.first||k%10!==0&&r.first===MOB_COUNT&&!r.won)return false
 }
 return validKit(s,valid,world)
}
function ends(s){let light=s.answers.reduce((n,x)=>n+(x===0),0);return ['dawn','throne',...(light>=4&&light<=6?['bells']:[])]}
function seedRand(n){return ()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296}}
function stamp(s){return JSON.stringify(s)}
function enter(world,s,id,now){
 if(!Number.isInteger(id)||id<1||id>s.open||s.ending||!MODES.includes(s.difficulty))throw Error('Khóa đường');
 s.at=id;
 let rec=record(s,id),def=expandMap(world.maps[id-1]),rand=seedRand(def.seed),conf=world.plan;
 let h=conf.G01,mode=MODES.indexOf(s.difficulty),pressure=difficultyScale(mode)/100;
 const tuning=TEAM17.G01||{},scout=TEAM17.S01||{},speed=Number(tuning.baseSpeed||325);
 const hero={x:FIELD_W/2,y:FIELD_H/2,r:17,aim:0,face:1,...levelStats(s,h),speed,ward:Math.min(.42,s.gifts[1]*.045),pot:2,waveMax:(+h.wave)*(.97**s.gifts[2]),wave:0,roll:0,ifr:0,cut:0,slow:0,dash:0,anim:0};
 hero.hp=hero.max;
 const e={world,s,rec,def,hero,mon:[],shot:[],zones:[],fx:[],blocks:[],now,age:0,mode:rec.won&&s.open===id?'reward':'play',boss:null,conf,last:'',random:rand,
  bounds:{w:FIELD_W,h:FIELD_H},pressure,aggro:Number(tuning.aggro||325)+22*(mode-1)+def.chapter*3,cap:Number(tuning.cap||10)+mode-1,
  heal:Number(tuning.heal||2)/100,healEvery:[1,3,7][mode],modeIndex:mode,engaged:[],pace:scout.pace||'steady'};
 const spin=rand()*TAU;
 // Markers delimit the districts. Keep the opening and spawn anchors clear.
 for(let i=0;i<18+id%5;i++){
  const q={x:170+rand()*(FIELD_W-340),y:130+rand()*(FIELD_H-260),r:23+rand()*8};
  if(dist(q,hero)>238&&e.blocks.every(a=>dist(a,q)>143))e.blocks.push(q)
 }
 const hpScale=difficultyHP(s.difficulty);
 // A seeded shuffle avoids repeating the same family in every column while
 // preserving each actor’s anchor across travel, save/reload and revival.
 const cells=Array.from({length:MOB_COUNT},(_,j)=>j);
 for(let j=cells.length-1;j>0;j--){
  const n=Math.floor(rand()*(j+1));[cells[n],cells[j]]=[cells[j],cells[n]]
 }
 for(let i=0;i<MOB_COUNT;i++){
  let u=def.units[i],stat=TYPES[u.kind],v=u.variant,cell=cells[i];
  const row=Math.floor(cell/12),col=cell%12,arc=col/11*Math.PI;
  let x=(col+.5)*FIELD_W/12,y=(row+.5)*FIELD_H/11;
  if(scout.spawn==='stagger')x+=(row%2?-1:1)*55;
  else if(scout.spawn==='arc')y+=Math.sin(arc*2+row*.77)*48;
  else {x+=Math.cos(row*1.7+spin)*48;y+=Math.sin(col*1.7+spin)*32}
  x+=rand()*53-26;y+=rand()*35-17;
  const p={x,y};
  if(dist(hero,p)<174){
   let a=Math.atan2(p.y-hero.y,p.x-hero.x);
   p.x=hero.x+179*Math.cos(a);p.y=hero.y+179*Math.sin(a)
  }
  for(let rock of e.blocks)if(dist(rock,p)<rock.r+47){
   let a=Math.atan2(p.y-rock.y,p.x-rock.x);
   p.x=rock.x+Math.cos(a)*(rock.r+48);p.y=rock.y+Math.sin(a)*(rock.r+48)
  }
  x=clamp(p.x,75,FIELD_W-75);y=clamp(p.y,73,FIELD_H-73);
  let a=rand()*TAU,info=mobInfo(u.kind,v);
  const strength=(.85+v*.025)*(v===10?1.16:1),pace=(e.pace==='swift'?1.1:1)*(v===7?1.23:1)*(1+.07*(mode-1));
  let m={...info,i,id:u.id,kind:u.kind,variant:v,boss:false,x,y,r:stat[4],max:Math.ceil(stat[2]*def.hp*hpScale*strength),
   speed:stat[3]*def.speed*pace*1.35,hit:def.damage*pressure*(.90+v*.022),
   sx:x,sy:y,deadAt:rec.dead[i],aim:a,wind:0,cool:250+rand()*870,seq:0,flash:0,stun:0,dash:0,anim:rand()*5,
   state:'patrol',alert:0,patrolAngle:a,patrolRadius:34+rand()*34,patrolSpin:(rand()<.5?-1:1)*(.52+rand()*.57)};
  m.hp=m.deadAt===null?m.max:0;m.returning=!!rec.seen[i];e.mon.push(m)
 }
 if(def.boss&&rec.first===MOB_COUNT&&!rec.won)arrive(e);
 else revive(e,now);
 return e
}
function revive(e,now){
 if(e.boss||(e.def.boss&&e.rec.first===MOB_COUNT&&!e.rec.won))return;
 for(const m of e.mon)if(m.hp<=0&&reborn(m,now)){
  Object.assign(m,{x:m.sx,y:m.sy,hp:m.max,deadAt:null,deathAge:undefined,hurtAt:undefined,cool:1300,dash:0,stun:0,wind:0,flash:0,seq:0,lift:0,alert:0,state:'patrol',struck:undefined,crowned:false,guard:false,flankUntil:0,hasteUntil:0});
  m.returning=true;e.rec.dead[m.i]=null;e.dirty=true;event(e,m,'rise',32,'Hồi sinh')
 }
}
function arrive(e){
 if(e.boss||e.rec.won||!e.def.boss||e.rec.first!==MOB_COUNT)return;
 // A sealed boss arena excludes every ordinary actor, including earlier revivals.
 e.bounds={w:W,h:H};e.blocks=[];e.shot=[];e.zones=[];e.fx=[];e.engaged=[];
 for(const u of e.mon){
  u.sx=u.x=clamp(u.sx/3,65,W-65);u.sy=u.y=clamp(u.sy/3,65,H-65);
  u.wind=u.stun=u.dash=u.alert=u.lift=0;u.hp=0;u.cast=null;u.deathAge=undefined
 }
 Object.assign(e.hero,{x:324,y:H/2,face:1,aim:0,ifr:1100,wave:0,dash:0,slow:0,pending:false,hp:e.hero.max,pot:2});
 const d=e.def.boss,hp=bossHP(e.world,d,e.s.difficulty);
 const m={i:MOB_COUNT,id:d.id,kind:11+d.id,boss:true,x:W-240,y:H/2,r:37,casts:0,moves:0,trail:[],max:hp,hp,hit:d.damage*e.pressure,speed:55+4*d.id,wind:0,cool:480,seq:0,stun:0,dash:0,flash:0,aim:Math.PI,anim:0,stage:1};
 e.boss=m;e.mon.push(m);e.last=BOSSES[d.id-1]+' xuất hiện';event(e,m,'ring',105);e.signal='boss'
}
function event(e,p,type,r,msg='',angle=0){
 e.fx.push({x:p.x,y:p.y,type,r,msg,angle,ttl:msg?690:340,life:msg?690:340})
}
function advance(e,answer,gift,ending,now){
 let s=e.s,k=s.at;if(e.mode!=='reward'||!e.rec.won||k!==s.open||s.ending)throw Error('Chưa đủ điều kiện');
 if(k%10===0){
  if(![0,1].includes(answer)||![0,1,2].includes(gift))throw Error('Thiếu lựa chọn');
  if(k===100&&!ends({answers:s.answers.concat(answer)}).includes(ending))throw Error('Kết thúc chưa mở');
  s.answers.push(answer);s.gifts[gift]++;
  if(k===100){s.ending=ending;e.mode='end';return e}
 }
 s.open++;return enter(e.world,s,s.open,now)
}
function move(e,p,dx,dy,ghost=false){
 let ox=p.x,oy=p.y;
 p.x+=dx;p.y+=dy;
 if(!ghost)for(let rock of e.blocks){
  let min=p.r+rock.r;
  if(Math.abs(p.x-rock.x)>=min||Math.abs(p.y-rock.y)>=min)continue;
  let d=dist(p,rock);
  if(d<min){
   let a=Math.atan2(p.y-rock.y,p.x-rock.x);let slide=((p.i||0)%2?1:-1);
   if(p!==e.hero&&Math.abs(dx*Math.sin(a)-dy*Math.cos(a))<.38*Math.hypot(dx,dy))a+=slide*Math.hypot(dx,dy)/min;
   p.x=rock.x+min*Math.cos(a);p.y=rock.y+min*Math.sin(a)
  }
 }
 p.x=clamp(p.x,34+p.r,e.bounds.w-34-p.r);p.y=clamp(p.y,28+p.r,e.bounds.h-28-p.r);
 let step=Math.hypot(p.x-ox,p.y-oy);p.anim+=step/12;
 p.travel=(p.travel||0)+step;p.walk=step>0?e.age:p.walk
}
function harm(e,m,n,now,heavy=false){
 if(m.hp<=0||e.mode!=='play')return;
 if(m.boss&&m.id>=8){
  if(heavy){
   if(m.plated)event(e,m,'ring',55,'Vỡ giáp');
   m.plated=false;m.chain=0;
  }else{
   m.chain=(m.chain||0)+1;
   if(m.chain>10-(m.id-8)*2&&!m.plated){m.plated=true;e.last='Dùng Sóng chuông ở gần để phá giáp'}
   if(m.plated)n*=.36-(m.id-8)*.07;
  }
 }
 if(!heavy&&m.kind===1&&e.conf.G02.warden==='shield'&&m.wind<=0&&
    (e.hero.x-m.x)*Math.cos(m.aim)+(e.hero.y-m.y)*Math.sin(m.aim)>0)n*=.62;
 if(!m.boss){
  if(!heavy&&m.variant===1)n*=.8;
  if(m.guard){if(!heavy)n*=.48;m.guard=false}
  m.alert=e.age+2400
 }
 m.hurtAt=e.age;n=Math.max(1,Math.round(n));m.hp=Math.max(0,m.hp-n);m.flash=115;
 event(e,m,'hit',m.r,String(n));
 if(!m.hp){
  m.wind=0;m.dash=0;m.lift=0;m.cast=null;m.deadAt=now;m.deathAge=e.age;
  if(!m.boss){
   e.rec.dead[m.i]=now;
   if(m.variant===3)zone(e,m,68,m.hit,760);
   if(!e.rec.seen[m.i]){
    e.rec.seen[m.i]=true;e.rec.first++;drop(e,m);
    if(e.rec.first%e.healEvery===0)e.hero.hp=Math.min(e.hero.max,e.hero.hp+Math.ceil(e.hero.max*e.heal))
   }
   if(e.rec.first===MOB_COUNT&&e.def.boss&&!e.rec.won)arrive(e)
  }
  if((m.boss||e.rec.first===MOB_COUNT&&!e.def.boss)&&!e.rec.won){
   e.rec.won=true;if(m.boss)refreshLevel(e);e.mode='reward';e.shot=[];e.zones=[];e.signal='win'
  }
  e.dirty=true
 }
}
function damage(e,n,slow=false){
 const h=e.hero;if(h.ifr>0||h.hp<=0||e.mode!=='play')return false;
 n=Math.max(1,Math.round(n*(1-h.ward)*(1-kitStats(e).armor)*(e.boss?.cast&&kitStats(e).special===10?.82:1)));h.hp=Math.max(0,h.hp-n);h.ifr=e.modeIndex===2?360:460;h.hurtAt=e.age;e.signal='hurt';if(slow)h.slow=kitStats(e).special===4?450:1350;
 event(e,h,'ouch',23,'−'+n);
 if(!h.hp){e.s.deaths++;e.mode='dead';e.dirty=true}
 return true
}
function player(e,dt,key){
 const h=e.hero,sec=dt/1000,stats=kitStats(e);
 for(let k of ['cut','roll','wave','ifr','dash','slow'])h[k]=Math.max(0,h[k]-dt);
 let x=key.x||0,y=key.y||0,len=Math.hypot(x,y);
 if(len>1){x/=len;y/=len}
 if(key.roll&&h.roll<=0){h.dash=165;h.roll=1440-stats.dodge*2-(stats.special===8?240:0);h.ifr=360+stats.dodge+(stats.special===1?100:0);h.evadeAt=e.age;h.dir=len>.01?Math.atan2(y,x):h.aim;event(e,h,'dash',46)}
 if(h.dash>0)move(e,h,sec*805*Math.cos(h.dir),sec*805*Math.sin(h.dir));
 else if(len>.01)move(e,h,sec*x*h.speed*(h.slow?.62:1),sec*y*h.speed*(h.slow?.62:1));
 // Archers on hard difficulty can lead a consistent run, never a roll.
 h.vx=h.dash?0:x*h.speed*(h.slow?.62:1);h.vy=h.dash?0:y*h.speed*(h.slow?.62:1);
 if(x&&e.age-(h.swingAt??-999)>170)h.face=Math.sign(x);
 if(key.flask&&h.pot&&h.hp<h.max){let n=Math.min(h.max-h.hp,+e.conf.G01.flask+Math.round(stats.heal)+(stats.special===5?25:0)+h.potionBonus);h.hp+=n;h.pot--;h.healAt=e.age;event(e,h,'heal',25,'+'+n);e.signal='heal'}
 let nearest=null,d=1e6;
 for(let m of e.mon)if(m.hp>0&&dist(h,m)<d){nearest=m;d=dist(h,m)}
 if(nearest&&d<185)h.aim=Math.atan2(nearest.y-h.y,nearest.x-h.x);
 else if(len>.01)h.aim=Math.atan2(y,x);
 if(key.wave&&h.wave<=0){
  h.chimeAt=e.age;h.wave=h.waveMax*(e.boss?1:.68)*(stats.link?.88:1)*(stats.special===6?.78:1);event(e,h,'wave',e.boss?207:239);e.signal='wave';
  e.shot=e.shot.filter(p=>dist(h,p)>(stats.special===2?360:212));
  for(const m of [...e.mon])if(m.hp&&dist(h,m)<(e.boss?201:233)+m.r){harm(e,m,h.atk*(m.boss?1:1.28)*(stats.special===7?1.23:1)*(1.85+e.s.gifts[2]*.1)*stats.wave*(stats.link?1.15:1),e.now,true);if(!m.boss)m.stun=440}
 }
 if(h.cut<=0&&(key.attack||key.auto&&nearest&&d<(e.boss?99:121)+nearest.r)){
  h.cut=e.boss?355:295;h.face=Math.sign(Math.cos(h.aim))||1;
  h.swingAt=e.age;h.swingAim=h.aim;h.pending=true
 }
 if(h.pending&&e.age-h.swingAt>=90){
  h.pending=false;event(e,h,'slash',e.boss?108:138,'',h.swingAim);e.signal='cut';
  for(let m of [...e.mon])if(m.hp&&dist(m,h)<(m.boss?106:135)+m.r&&(dist(h,m)<51||Math.cos(Math.atan2(m.y-h.y,m.x-h.x)-h.swingAim)>-.22))harm(e,m,h.atk*stats.blade*(m.boss?1:1.14)*(stats.special===3&&m.boss?1.17:1),e.now)
 }
}

function volley(e,m,num,spread=TAU,offset=0,scale=1){
 const full=spread===TAU;let sp=(146+e.def.chapter*8+(m.boss?24:0))*scale;
 for(let i=0;i<num;i++){
  let a=m.aim+offset+(full?TAU*i/num:(i-(num-1)/2)*spread/Math.max(1,num-1));
  e.shot.push({x:m.x,y:m.y,dx:Math.cos(a)*sp,dy:Math.sin(a)*sp,r:m.boss?10:7,t:4100,n:m.hit*(m.boss?.83:.92),slow:m.kind===11||m.kind===7,big:m.boss,owner:m.boss?null:m})
 }
}
function zone(e,p,r,n,t,slow=false){e.zones.push({x:p.x,y:p.y,r,n,t,max:t,slow})}
const aspects=['','charge','fan','quake','venom','fire','blink','hammer','crow','dragon','king'];
function chooseSkill(e,m){
 if(m.boss){
  let mods=e.conf.S02,second=['','fan',mods.two,'cross',mods.four,'ring',mods.six,'quake',mods.eight,'charge',mods.ten];
  return m.seq%3===1?second[m.id]:m.seq%3===2&&m.id>2?'charge':aspects[m.id]
 }
 return m.ids[m.seq%3]
}
function preparePack(e){
 let h=e.hero,list=e.engaged;
 list.length=0;
 for(let m of e.mon){
  if(m.boss||m.hp<=0)continue;
  m.alert=Math.max(0,m.alert||0);
  const reach=e.aggro+(m.ranged?68:0)+(m.variant===7?52:0)+(m.alert>e.age?185:0);
  let x=h.x-m.x,y=h.y-m.y;
  m.engaged=false;
  if(x*x+y*y<reach*reach||m.wind>0||m.dash>0){
   m.distance2=x*x+y*y;
   list.push(m)
  }
 }
 // Reserve slots for telegraphed attacks before recruiting nearby allies.
 // A quick roll through two packs must not trigger two full volleys at once.
 if(list.length>e.cap){
  list.sort((a,b)=>+(b.wind>0||b.dash>0)-+(a.wind>0||a.dash>0)||a.distance2-b.distance2||a.i-b.i);
  list.length=e.cap
 }
 for(const m of list){m.engaged=true;m.alert=e.age+1550}
}
function patrol(e,m,dt){
 // Distant enemies still travel in real world space, with an individual orbit.
 // They return to their initial patrol when they lose sight of the player.
 const a=m.patrolAngle+e.age*.001*m.patrolSpin;
 const dx=m.sx+Math.cos(a)*m.patrolRadius-m.x,dy=m.sy+Math.sin(a)*m.patrolRadius*.74-m.y;
 const d2=dx*dx+dy*dy;
 if(d2<.0001)return;
 const step=Math.min(1,m.speed*(d2>14000?.8:.57)*dt*.001/Math.sqrt(d2));
 m.state=d2>14000?'return':'patrol';
 m.aim=Math.atan2(dy,dx);
 m.cool=Math.max(0,m.cool-dt);
 const air=[3,5,8,10].includes(m.kind);
 move(e,m,dx*step,dy*step,air)
}
function mobMove(e,m,dt){
 if(!m.engaged){patrol(e,m,dt);return}
 let h=e.hero,dx=h.x-m.x,dy=h.y-m.y,d=Math.sqrt(dx*dx+dy*dy),a=Math.atan2(dy,dx);
 const side=m.i%2?-1:1,skill=chooseSkill(e,m),sec=dt*.001;
 const range=m.ranged?390:['leap','rush','charge','blink','swoop','feather','shade','trample'].includes(skill)?246:
  ['sonic','lance','talons','chill','howl','bulwark','hunger','scythe'].includes(skill)?151:70;
 m.state='chase';m.aim=a;m.cool-=dt;
 if((m.variant===10||m.returning)&&!m.crowned){
  m.crowned=true;
  if(TEAM17.S02?.born==='shield'){m.guard=true;event(e,m,'ring',32,'Hộ giáp')}
  else {
   let n=0;
   for(let ally of e.mon)if(ally!==m&&!ally.boss&&ally.hp>0&&dist(ally,m)<310){
    ally.flankUntil=e.age+2900;ally.alert=e.age+2900;if(++n===2)break
   }
  }
 }
 if(m.cool<=0&&d<=range){
  const lead=m.ranged&&e.modeIndex===2?.22+.012*e.def.chapter:0;
  m.target={x:clamp(h.x+lead*(h.vx||0),0,e.bounds.w),y:clamp(h.y+lead*(h.vy||0),0,e.bounds.h)};
  if(lead)m.aim=Math.atan2(m.target.y-m.y,m.target.x-m.x);
  m.skill=skill;
  m.wind=m.delay=Math.max(275,(m.ranged?620:535)-15*e.def.chapter-(e.modeIndex===2?66:e.modeIndex===0?-28:0));
  m.state='wind';return
 }
 let v=m.speed*(m.hasteUntil>e.age?1.24:1);
 if(e.pace==='surge')v*=1+.27*Math.sin(e.age*.004+m.patrolAngle);
 if(m.ranged&&d<217){
  a+=d<137?Math.PI:side*Math.PI/2;v*=.7;m.state='kite'
 }else if(d<40)v=0;
 else if((m.variant===4||m.flankUntil>e.age||m.kind===5||m.kind===8)&&d>86)a+=side*.65;
 let vx=v*Math.cos(a),vy=v*Math.sin(a);
 for(let other of e.engaged){
  if(other===m||!other.hp)continue;
  let x=m.x-other.x,y=m.y-other.y,min=m.r+other.r+6;
  if(x*x+y*y>=min*min)continue;
  let gap=Math.sqrt(x*x+y*y)||1,k=4*(min-gap)/gap;
  vx+=x*k;vy+=y*k
 }
 move(e,m,vx*sec,vy*sec,[3,5,8,10].includes(m.kind))
}
function mobAttack(e,m){
 let skill=m.skill,h=e.hero,n=m.hit,d=dist(h,m),p=m.target;
 let a=m.aim,point=(q,r,b=a)=>({x:q.x+Math.cos(b)*r,y:q.y+Math.sin(b)*r});
 const hit=(amount=n,slow=false)=>strike(e,m,amount,slow);
 const front=Math.cos(Math.atan2(h.y-m.y,h.x-m.x)-a)>-.15||d<m.r+h.r;
 const ring=(q,r,delay,slow=false,factor=1)=>{zone(e,q,r,n*factor,delay,slow);e.zones.at(-1).owner=m};
 m.struck=e.age;m.state='recover';
 switch(skill){
  case 'howl':
   for(let q of e.engaged)if(q.hp&&dist(q,m)<240){q.hasteUntil=e.age+2900;q.cool*=.55}
   ring(m,142,430,true,.52);break;
  case 'bulwark':
   for(let q of e.engaged)if(q.hp&&dist(q,m)<162){q.guard=true;event(e,q,'ring',38)}
   if(d<88&&front)hit();break;
  case 'rain':
   for(let i=-1;i<=1;i++)ring(point(p,76*i,a+1.17),51,710+i*160);break;
  case 'shade':
   ring(m,69,600,true);move(e,m,p.x-m.x+Math.sin(a)*81,p.y-m.y-Math.cos(a)*81,true);ring(m,93,510,true);break;
  case 'wisp':
   volley(e,m,3,.35,0,.83);
   for(let v of e.shot.slice(-3)){v.siphon=true;v.slow=true}
   break;
  case 'scythe':
   if(d<131&&front)hit(n*1.12);
   for(let i of [-1,1])ring(point(m,90,a+i*.66),57,480);break;
  case 'geyser':
   for(let i=0;i<3;i++)ring(point(p,53*i),47+13*i,450+316*i,true,.76);break;
  case 'hunger':
   if(d<166&&front&&hit(n*.93))m.hp=Math.min(m.max,m.hp+Math.ceil(m.max*.37));
   ring(p,62,535);break;
  case 'flare':
   volley(e,m,8,TAU,0,1.17);ring(m,110,485);break;
  case 'cocoon':
   for(let i=0;i<4;i++)ring(point(p,94,a+i*TAU/4),54,595,true,.71);
   ring(p,64,910,true);break;
  case 'trample':case 'feather':case 'leap':case 'charge':case 'rush':case 'swoop':
   if(skill==='feather')volley(e,m,4,1.45);
   if(skill==='trample')for(let i=0;i<3;i++)ring(point(m,85*i),48,460+130*i,true,.62);
   m.dash=m.dashSpan=skill==='charge'?395:skill==='swoop'||skill==='feather'?335:skill==='trample'?428:290;m.touched=false;m.state='dash';break;
  case 'rend':if(d<85&&front)hit(n*1.32);break;
  case 'shield':if(d<85&&front)hit();m.guard=true;break;
  case 'bash':if(d<89&&front&&hit(n*1.07))move(e,h,Math.cos(a)*44,Math.sin(a)*44);break;
  case 'twice':if(d<85&&front)hit();ring(m,84,508);break;
  case 'drain':if(d<89&&front&&hit(n*1.08))m.hp=Math.min(m.max,m.hp+Math.ceil(m.max*.24));break;
  case 'cleave':if(d<100&&Math.cos(Math.atan2(h.y-m.y,h.x-m.x)-a)>-.15)hit(n*1.48);ring(point(m,66),61,540);break;
  case 'lance':if(d<161&&Math.cos(Math.atan2(h.y-m.y,h.x-m.x)-a)>.89)hit(n*1.42);break;
  case 'talons':for(let s of [-1,1])ring(point(p,s*35,a+Math.PI/2),48,s<0?260:475);break;
  case 'sonic':if(d<165)hit(n*.83,true);ring(m,118,520,true);break;
  case 'chill':ring(p,101,330,true);break;
  case 'blink':move(e,m,p.x+Math.cos(a)*49-m.x,p.y+Math.sin(a)*49-m.y,true);ring(m,80,465);break;
  case 'double':volley(e,m,2,.18);break;
  case 'fan':volley(e,m,4,.63);break;
  case 'kite':volley(e,m,1,.1);move(e,m,-36*Math.cos(a),-36*Math.sin(a));break;
  case 'pierce':volley(e,m,1,.1,0,1.63);e.shot.at(-1).n*=1.32;break;
  case 'mend':
   for(let q of e.mon)if(q!==m&&q.hp&&!q.boss&&dist(q,m)<200){
    let n=Math.min(q.max-q.hp,Math.ceil(q.max*.12));
    if(n>0){q.hp+=n;event(e,q,'heal',20,'+'+n)}
   }
   volley(e,m,1,.12);break;
  case 'curse':ring(p,87,540);ring(point(p,70),54,840);break;
  case 'thorns':for(let s of [-1,0,1])ring(point(p,s*74,a+1.571),42,500+s*130);break;
  case 'venom':ring(p,75,590,true);ring(p,57,1260,true,.72);break;
  case 'spit':volley(e,m,3,.46);break;
  case 'mire':ring(p,108,775,true,.8);break;
  case 'fire':volley(e,m,7);break;
  case 'spiral':volley(e,m,4);volley(e,m,4,TAU,.62,.63);break;
  case 'ember':ring(p,58,470);volley(e,m,2,.37);break;
  case 'web':ring(p,70,590,true);if(TEAM17.S02?.web==='poison')ring(p,46,1200,false,.6);break;
  case 'snare':ring(point(p,70),76,425,true);ring(p,61,780,true);break
 }
 if(m.variant===8)ring(p,47,890,true,.61);
 if(m.variant===9&&m.seq%2===1)ring(p,68,620,false,1.27);
 m.seq++;m.cool=(1820-e.def.chapter*36+e.random()*480)*(m.variant===5?.66:1)*(e.modeIndex===2?.82:e.modeIndex===0?1.08:1);
 event(e,m,'pulse',m.r+23)
}
function strike(e,m,n,slow){
 if(!damage(e,n,slow||m?.variant===2))return false;
 if(m?.variant===6&&m.hp>0)m.hp=Math.min(m.max,m.hp+Math.ceil(m.max*.14));
 return true
}
function execute(e,m){
 if(!m.boss)return mobAttack(e,m);
 m.struck=e.age;m.moves++;
 let a=m.skill,h=e.hero,n=m.hit,stage=m.stage;
 if(a==='charge'){m.dash=395;m.touched=false}
 else if(a==='drain'){
  if(dist(h,m)<179&&damage(e,n))m.hp=Math.min(m.max,m.hp+Math.floor(m.max*.05));
  volley(e,m,10)
 }else if(a==='mend'){
  for(let u of e.mon)if(u.hp&&dist(m,u)<235&&!u.boss)u.hp=Math.min(u.max,u.hp+Math.ceil(u.max*.11));
  volley(e,m,1,.25)
 }else if(a==='blink'){
  move(e,m,h.x+Math.cos(m.aim)*66-m.x,h.y+Math.sin(m.aim)*66-m.y,true);zone(e,m,91,n,590);volley(e,m,6+stage*2)
 }else if(a==='venom'||a==='quake'){
  zone(e,m.target,110,n,620,a==='venom');
  for(let i=0;i<stage+2;i++){let ang=TAU*i/(stage+2);zone(e,{x:h.x+145*Math.cos(ang),y:h.y+145*Math.sin(ang)},78,n,810,true)}
 }else if(a==='hammer'||a==='king'){
  zone(e,m,149,n,520);volley(e,m,8+stage*2);zone(e,m.target,92,n,690)
 }else if(a==='spiral'||a==='crow'){
  volley(e,m,7,TAU,0,.82);volley(e,m,7,TAU,.33,1.24)
 }else if(a==='dragon')volley(e,m,6+stage,1.7,0,1.3);
 else if(a==='fan')volley(e,m,3+stage,.94);
 else if(a==='cross'){volley(e,m,4);volley(e,m,4,TAU,.785,.68)}
 else volley(e,m,8+stage*2);
 if(stage>=2)zone(e,h,65,n,880);
 if(stage>=3)volley(e,m,6,TAU,.25,.88);
 event(e,m,'pulse',m.r+32);
 m.seq++;m.cool=Math.max(350,1270-m.id*58-stage*95)
}
function enemy(e,m,dt){
 if(m.hp<=0)return;
 let h=e.hero,sec=dt/1000;
 m.flash=Math.max(0,m.flash-dt);const stunned=m.stun>0;m.stun=Math.max(0,m.stun-dt);
 if(stunned){if(m.lift>0)m.lift=Math.max(0,m.lift-dt*.18);m.dash=0;m.wind=0;m.cast=null;m.struck=e.age;return}
 if(!m.dash&&!m.cast&&m.lift>0)m.lift=Math.max(0,m.lift-dt*.18);
 if(m.boss){
  const t=phase(m.hp,m.max,m.id);
  if(!m.trail.length||e.age-m.trail.at(-1).time>=48){
   m.trail.push({x:m.x,y:m.y,lift:m.lift||0,time:e.age});if(m.trail.length>+e.world.design.G06.echo)m.trail.shift()
  }
  if(t>m.stage){m.moves=99;m.stage=t;m.cool=0;event(e,m,'ring',133,'Giai đoạn '+t);volley(e,m,4+t)}
  if(casting(e,m,dt))return;
  if(m.wind<=0&&m.dash<=0&&(!m.casts||m.moves>=cadence(m.stage,m.id))&&m.cool<=dt){special(e,m);casting(e,m,dt);return}
 }
 if(m.dash>0){
  m.dash=Math.max(0,m.dash-dt);
  if(!m.boss&&(m.skill==='leap'||m.skill==='swoop'||m.skill==='feather'))m.lift=Math.sin(Math.PI*m.dash/m.dashSpan)*(m.skill==='leap'?26:44);
  const air=m.boss||[3,5,8,10].includes(m.kind);
  move(e,m,660*sec*Math.cos(m.aim),660*sec*Math.sin(m.aim),air);
  if(!m.touched&&dist(h,m)<m.r+h.r&&(m.lift||0)<28){m.touched=true;strike(e,m,m.hit*1.25)}
  if(!m.dash){m.lift=0;m.struck=e.age;m.state='recover'}
  return
 }
 if(m.wind>0){m.wind=Math.max(0,m.wind-dt);if(!m.wind)execute(e,m);return}
 if(!m.boss)return mobMove(e,m,dt);
 let d=dist(h,m),ang=Math.atan2(h.y-m.y,h.x-m.x);
 m.cool-=dt;m.aim=ang;
 const skill=chooseSkill(e,m);
 if(m.cool<=0&&d<=585){
  m.target={x:h.x,y:h.y};m.skill=skill;m.wind=m.delay=Math.max(395,850-m.id*26-m.stage*48);return
 }
 let a=ang,v=m.speed*(1+.08*(m.stage-1));
 if(d<m.r+24)v=0;
 if(d<170){a+=Math.PI*.57;v*=.8}
 if(d>165)a+=.25*Math.sin(e.age/470+m.id);
 let dx=v*Math.cos(a),dy=v*Math.sin(a);
 for(let o of e.mon)if(o!==m&&o.hp>0){
  let gap=dist(m,o)||1,over=m.r+o.r+6-gap;
  if(over>0){dx+=over*(m.x-o.x)*3/gap;dy+=over*(m.y-o.y)*3/gap}
 }
 move(e,m,dx*sec,dy*sec,true);
}
function tick(e,ms,key={},now=Date.now()){
 if(e.mode!=='play')return;
 const dt=clamp(ms,0,50);const before=e.age;e.age+=dt;e.now=now;
 const chapter=e.def.chapter,period=5600-270*chapter;
 if(chapter>=2&&Math.floor(before/period)<Math.floor(e.age/period)){
  zone(e,e.hero,58+chapter*2,e.def.damage*1.3*e.pressure,1030-chapter*26,chapter>=7);
  if(chapter>=5)zone(e,{x:e.bounds.w-e.hero.x,y:e.bounds.h-e.hero.y},93,e.def.damage*e.pressure,770);
 }
 revive(e,now);e.fx=e.fx.filter(z=>(z.ttl-=dt)>0);
 player(e,dt,key);grab(e);if(e.mode!=='play')return;
 preparePack(e);
 for(let m of e.mon)enemy(e,m,dt);
 // Smooth acceleration at toe-off, slow the gait on landing. Never cycle a run
 // while the boss is on a scripted flight path or the hero is dodging.
 for(let m of [e.hero,...e.mon]){
  let moving=m.walk===e.age&&!m.cast&&!(m.dash>0);
  m.strideWeight=clamp((m.strideWeight||0)+(moving?dt/145:-dt/175),0,1);
  let step=(m.travel||0)-(m.lastTravel||0);
  if(moving)m.footPhase=(m.footPhase||0)+Math.min(step,dt*.255);
  m.lastTravel=m.travel||0
 }
 e.shot=e.shot.filter(p=>{
  p.x+=p.dx*dt/1000;p.y+=p.dy*dt/1000;p.t-=dt;
  if(p.t<=0||p.x<0||p.x>e.bounds.w||p.y<0||p.y>e.bounds.h)return false;
  if(dist(p,e.hero)<p.r+e.hero.r){
   if(strike(e,p.owner,p.n*(kitStats(e).special===9?.75:1),p.slow)&&p.siphon&&p.owner?.hp){
    p.owner.hp=Math.min(p.owner.max,p.owner.hp+Math.ceil(p.owner.max*.22));event(e,p.owner,'heal',22)
   }
   return false
  }
  return true
 });
 e.zones=e.zones.filter(z=>{z.t-=dt;if(z.t>0)return true;
  if(inside(z,e.hero))strike(e,z.owner,z.n,z.slow);event(e,z,'pulse',z.r);if(z.royal)impact(e,z);return false});
 if(e.fx.length>130)e.fx=e.fx.slice(-130);
}



// These strings are translated only at the presentation boundary. The same
// actors, timestamps and attack IDs survive switching language during a fight.
if(typeof register17==='function')register17({
 'Lang xám':'Gray Wolf',
 'Lao thẳng khi thấy con mồi.':'Charges straight at its prey.',
 'Lính khiên':'Shield Guard',
 'Chịu ít sát thương từ phía trước, trừ sóng chuông.':'Blocks part of a frontal hit. Bell Wave bypasses the shield.',
 'Cung thủ gai':'Thorn Archer',
 'Giữ khoảng cách, ngắm trước khi bắn.':'Keeps its distance and takes aim before firing.',
 'Hồn lạnh':'Frost Wraith',
 'Hút máu hoặc dịch chuyển sau lưng.':'Drains health or slips behind you.',
 'Tu sĩ sương':'Mist Priest',
 'Chữa đồng đội hoặc rải vùng nguyền.':'Heals allies or curses the ground.',
 'Quạ mỏ sắt':'Ironbeak Raven',
 'Vờn quanh rồi bổ xuống.':'Circles its prey, then dives.',
 'Lính xương':'Skeleton Guard',
 'Tấn công hai nhịp liên tiếp.':'Strikes twice in quick succession.',
 'Cóc đầm lầy':'Marsh Toad',
 'Phun đầm độc, chậm nhưng nguy hiểm.':'Slow but deadly. Spits pools of poison.',
 'Dơi đỏ':'Red Bat',
 'Bám sườn và rút máu.':'Flanks you and drains your health.',
 'Kỵ sĩ lưu đày':'Exiled Knight',
 'Phi nước đại dọc đường cảnh báo.':'Gallops along the marked path.',
 'Đốm lửa ma':'Ghost Flame',
 'Bắn cầu lửa ra nhiều hướng.':'Hurls fireballs in several directions.',
 'Nhện dệt đêm':'Night Spider',
 'Giăng tơ làm chậm bước chân.':'Spins webs that slow you down.',
 'Hươu Gác Mộ':'Gravekeeper Stag',
 'Lão Lái Đò':'Old Ferryman',
 'Hiệp Sĩ Đá':'Stone Knight',
 'Mãng Xà Hồ Sâu':'Serpent of the Deep',
 'Viện Trưởng Đỏ':'Crimson Abbot',
 'Nữ Vương Sương':'Frost Queen',
 'Thợ Rèn Sấm':'Thunder Smith',
 'Kỵ Sĩ Quạ':'Raven Knight',
 'Rồng Tro':'Ash Dragon',
 'Vua Không Tên':'Nameless King',
 'Thương':'Spear',
 'Giáp':'Armor',
 'Chuông':'Bell',
 'Rừng Thẳm':'Deepwood',
 'Giữ địa bàn, di chuyển theo vòng tuần tra.':'Patrols its territory in a circle.',
 'Thiết Giáp':'Ironclad',
 'Giáp dày giảm đòn thường. Sóng chuông xuyên giáp.':'Heavy armor weakens basic attacks. Bell Wave pierces it.',
 'Băng Lam':'Blue Ice',
 'Đòn trúng khiến bước chân nặng hơn.':'Slows you with each hit.',
 'Tro Đỏ':'Red Ash',
 'Bùng lửa tại chỗ sau khi gục ngã.':'Bursts into flames on death.',
 'Dạ Tinh':'Night Star',
 'Đánh vòng sườn thay vì đuổi thẳng.':'Circles around to your flank.',
 'Hoàng Kim':'Golden',
 'Rút ngắn thời gian nghỉ giữa hai đòn.':'Recovers more quickly between attacks.',
 'Huyết Nguyệt':'Blood Moon',
 'Hút sinh lực mỗi lần gây sát thương.':'Steals health whenever it deals damage.',
 'Gió Lốc':'Whirlwind',
 'Di chuyển nhanh, truy đuổi xa hơn.':'Moves faster and pursues you farther.',
 'Độc Nha':'Venomfang',
 'Rải độc tại vị trí đang nhắm đến.':'Poisons the ground around its target.',
 'Sấm Tím':'Violet Thunder',
 'Gọi thêm một tia sét sau mỗi hai đòn.':'Calls down lightning every other attack.',
 'Vương Miện':'Crowned',
 'Được giáp hộ mệnh hoặc lính hộ vệ khi giao chiến.':'Gains a shield or calls allies when combat begins.',
 'Tiếng hú bầy đàn':'Pack Howl',
 'Thành lũy':'Bulwark',
 'Mưa tên':'Arrow Rain',
 'Phân bóng':'Shadow Split',
 'Đèn dẫn hồn':'Soul Lantern',
 'Mưa lông vũ':'Feather Storm',
 'Lưỡi hái':'Scythe',
 'Suối độc':'Venom Geyser',
 'Cơn khát':'Bloodlust',
 'Giày xéo':'Trample',
 'Bùng cháy':'Flare',
 'Kén tơ':'Silk Cocoon',
 'Vồ mồi':'Pounce',
 'Cắn xé':'Rend',
 'Nhảy chồm':'Leap',
 'Đập khiên':'Shield Bash',
 'Húc thẳng':'Charge',
 'Phá thế':'Guard Break',
 'Song tiễn':'Twin Arrows',
 'Quạt tên':'Arrow Fan',
 'Lùi bắn':'Retreating Shot',
 'Tên xuyên giáp':'Piercing Arrow',
 'Bước ma':'Ghost Step',
 'Hút máu':'Life Drain',
 'Hơi lạnh':'Frost Breath',
 'Chữa lành':'Mend',
 'Lời nguyền':'Curse',
 'Gai nhọn':'Thorns',
 'Bổ nhào':'Dive',
 'Vuốt chéo':'Cross Claw',
 'Chém đôi':'Double Slash',
 'Chém ngang':'Cleave',
 'Dịch độc':'Venom',
 'Phun axít':'Acid Spit',
 'Đầm lầy':'Bog',
 'Siêu âm':'Sonic Pulse',
 'Đâm thương':'Lance Thrust',
 'Hỏa cầu':'Fireball',
 'Lửa xoáy':'Fire Spiral',
 'Than hồng':'Embers',
 'Tơ độc':'Venom Web',
 'Bẫy tơ':'Web Snare',
 'Cần đủ 100 bản đồ.':'The world must contain exactly 100 maps.',
 'Sai thiết kế ':'Invalid design for ',
 'Sai hồ sơ ':'Invalid profile for ',
 'Thông số bản đồ ':'The settings for map ',
 ' không hợp lệ.':' are invalid.',
 'Sai trùm ':'Invalid boss ',
 'Sai mốc hồi sinh hoặc vị trí.':'Invalid respawn time or position.',
 'Độ khó không hợp lệ':'Invalid difficulty',
 'Khóa đường':'Route locked',
 'Hồi sinh':'Respawned',
 ' xuất hiện':' appears',
 'Chưa đủ điều kiện':'Map objectives incomplete',
 'Thiếu lựa chọn':'Choose an answer and a gift',
 'Kết thúc chưa mở':'Ending locked',
 'Vỡ giáp':'Armor broken',
 'Dùng Sóng chuông ở gần để phá giáp':'Use Bell Wave at close range to break armor',
 'Hộ giáp':'Shielded',
 'Giai đoạn ':'Phase '
});
