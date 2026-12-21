// Rewards are properties of the first seals on a map, never of the revival clock.
function newKit(){return {rank:[1,1,1,1],forge:Array(20).fill(0),slots:[-1,-1]}}
function relicId(k){return (k-1)%10===0?(k-1)/10:(k-1)%10===4?10+(k-5)/10:-1}
const relicNames=['Mũi thương Gạc Ngọc','Lao Đưa Đò','Kiếm Giữ Thành','Nanh Sóng Lục','Bút Kiếm Đỏ','Thương Sao Băng','Búa Gọi Sấm','Kiếm Lông Quạ','Rìu Nanh Rồng','Kiếm Của Vô Danh','Lá Rừng Thánh','Đèn Gọi Bóng','Khiên Thợ Nề','Vỏ Ốc Thì Thầm','Ấn Son Tu Viện','Hoa Hồng Trong Băng','Găng Tay Lò Sấm','Trâm Đầu Quạ','Trứng Phượng Hoàng','Vương Miện Vỡ'];
const shards=['Mảnh chuông','Quặng sao'];
// Total costs at each forge tier. Prices and unspent materials share a single
// ledger, so removing a weapon never refunds or duplicates its upgrades.
const FORGE_COST=[{blue:0,pink:0},{blue:1,pink:1},{blue:3,pink:3},{blue:5,pink:5}];
function inventory(s){
 let blue=0,pink=0,ids=[],kit=s.kit;
 for(let [k,r] of Object.entries(s.history)){
  if(r.taken&1)blue++;
  if(r.taken&2)pink++;
  if(r.taken&4)ids.push(relicId(+k))
 }
 for(const l of kit.forge){pink-=FORGE_COST[l].pink;blue-=FORGE_COST[l].blue}
 return {blue,pink,ids}
}
// XP is derived from seals, collected orbs and completed boss fights.
// Replaying a map or reloading a save cannot award a second copy.
function progression(s){
 let xp=0;
 for(const [n,r] of Object.entries(s.history))xp+=r.first+r.xp+(r.won&&n%10===0?30:0);
 const level=Math.min(50,1+Math.floor(xp/270)),earned=Math.min(196,Math.floor(xp/68));
 const points=earned-s.kit.rank.reduce((sum,v)=>sum+v-1,0);
 return {xp,level,earned,points,into:level===50?0:xp%270,next:level===50?0:270}
}
function levelStats(s,h){
 const level=progression(s).level,growth=(level-1)*99/49;
 return {level,atk:+h.hit+.54*growth+s.gifts[0]*1.9,max:+h.hp+Math.floor(2.65*growth)+s.gifts[1]*10,
  potionBonus:Math.round(.85*growth)}
}
function refreshLevel(e){
 const h=e.hero,stats=levelStats(e.s,e.conf.G01);
 if(stats.level===h.level)return;
 const old=h.max;Object.assign(h,stats);
 h.hp=Math.min(h.max,h.hp+h.max-old);
 event(e,h,'heal',36,'Lên cấp '+h.level);e.dirty=true
}
function validKit(s,valid,world=DEFAULT){
 let k=s.kit;
 if(!k||!Array.isArray(k.rank)||k.rank.length!==4||k.rank.some(x=>!valid(x,1,50))||!Array.isArray(k.forge)||k.forge.length!==20||k.forge.some(x=>!valid(x,0,3))||!Array.isArray(k.slots)||k.slots.length!==2)return false;
 for(let [n,r] of Object.entries(s.history)){
  let v=count(r.first),mask=(v>=2?1:0)|(v>=7?2:0)|(v>=4&&relicId(+n)>=0?4:0);
  if(!validLoot(s,+n,r,world)||!valid(r.taken,0,7)||(r.taken&~mask)||!Array.isArray(r.drops)||r.drops.length>3)return false;
  let used=r.taken;for(let p of r.drops){
   if(!p||![1,2,4].includes(p.bit)||p.bit&used||!Number.isFinite(p.x)||!Number.isFinite(p.y)||p.x<0||p.x>FIELD_W||p.y<0||p.y>FIELD_H)return false;
   used|=p.bit
  }
  if(mask!==used||v===MOB_COUNT&&r.drops.length)return false
 }
 let v=inventory(s);
 return progression(s).points>=0&&v.blue>=0&&v.pink>=0&&k.forge.every((l,i)=>!l||v.ids.includes(i))&&k.slots.every((id,i)=>id===-1||v.ids.includes(id)&&Math.floor(id/10)===i)
}
function safeDropPos(e,x,y){
 const pad=14,w=e.bounds.w,h=e.bounds.h;
 const point=(a,b)=>({x:clamp(a,51,w-51),y:clamp(b,51,h-51)});
 const free=p=>e.blocks.every(b=>dist(p,b)>=b.r+pad);
 const p=point(x,y);if(free(p))return p;
 // Sample deterministic nearby positions before falling back to a clear grid.
 for(let r=16;r<=192;r+=16)for(let i=0;i<24;i++){
  const q=point(x+Math.cos(i*TAU/24)*r,y+Math.sin(i*TAU/24)*r);
  if(free(q))return q;
 }
 for(let a=64;a<w-51;a+=64)for(let b=64;b<h-51;b+=64){let q=point(a,b);if(free(q))return q}
 return p;
}
function drop(e,m){
 let v=count(e.rec.first),bit=v===2?1:v===7?2:v===4&&relicId(e.def.id)>=0?4:0;
 if(bit)e.rec.drops.push({...safeDropPos(e,m.x,m.y),bit});
 lootRoll(e,m);refreshLevel(e);
 if(v===MOB_COUNT)grab(e,true)
}
function grab(e,all=false){
 let r=e.rec;
 if(r.bonus.length&&lootGrab(e,all))refreshLevel(e);
 if(!r.drops.length)return;
 r.drops=r.drops.filter(p=>{
  if(!all&&dist(e.hero,p)>+e.world.design.G01.radius)return true;
  let i=relicId(e.def.id),title=p.bit===4?relicNames[i]:shards[p.bit-1];
  r.taken|=p.bit;event(e,p,'heal',30,'+ '+title);e.dirty=true;
  if(p.bit===4){let slot=+(i>=10);if(e.s.kit.slots[slot]===-1)e.s.kit.slots[slot]=i}
  e.last=title+' · I mở túi';return false
 })
}
function equip(e,i){
 if(!Number.isInteger(i)||!inventory(e.s).ids.includes(i))return false;
 let slots=e.s.kit.slots;slots[+(i>=10)]=i;e.dirty=true;return true
}
function unequip(e,slot){
 if((slot!==0&&slot!==1)||e.s.kit.slots[slot]===-1)return false;
 e.s.kit.slots[slot]=-1;e.dirty=true;return true
}
function compareItem(e,id){
 if(!Number.isInteger(id)||id<0||id>=relicNames.length)return null;
 const ledger=inventory(e.s);
 if(!ledger.ids.includes(id))return null;
 const kit=e.s.kit,slot=+(id>=10),currentId=kit.slots[slot],level=kit.forge[id];
 const cost=FORGE_COST[level],next=FORGE_COST[level+1];
 const blue=next?next.blue-cost.blue:0,pink=next?next.pink-cost.pink:0;
 const canForge=!!next&&blue<=ledger.blue&&pink<=ledger.pink;
 // Do not briefly mutate the real slots during a preview. Also recalculate
 // the set bonus on each side because a single replacement can break a pair.
 const preview={slots:kit.slots.slice(),forge:kit.forge.slice(),rank:kit.rank};
 const now=kitStats(e);
 preview.slots[slot]=-1;
 const without=kitStats(e,preview);
 preview.slots[slot]=id;
 const after=kitStats(e,preview);
 let upgraded=null;
 if(next){preview.forge[id]++;upgraded=kitStats(e,preview)}
 return {slot,id,currentId,level,now,after,without,upgraded,blue,pink,canForge}
}
function forge(e,i){
 if(!compareItem(e,i)?.canForge)return false;
 e.s.kit.forge[i]++;e.dirty=true;return true
}
function upgrade(e,i,steps=1){
 const k=e.s.kit;
 if(!Number.isInteger(i)||i<0||i>=4||!Number.isInteger(steps)||steps<1||steps>49)return false;
 const cost=upgradeCost(k.rank[i]);
 if(!cost)return false;
 const n=Math.min(steps,50-k.rank[i],Math.floor(progression(e.s).points/cost));
 if(!(n>0))return false;
 k.rank[i]+=n;e.dirty=true;return true
}
function kitStats(e,kit=e.s.kit){
 let {rank:r,slots:[a,b],forge:f}=kit,c=e.def.chapter,g=e.world.design.G01,z=e.world.design.S01;
 const link=a===c-1&&b===c+9,step=5/49;
 return {blade:1+((r[0]-1)*step*g.blade+(a<0?0:5+3*f[a]+(a===c-1?8:0)))/100,
 wave:1+(r[1]-1)*step*g.wave/100,dodge:(r[2]-1)*step*z.dodge,heal:(r[3]-1)*step*g.heal,link,
 armor:b<0?0:(4+2*f[b]+(b===c+9&&e.boss?+z.ward:0))/100,
 special:link?c:0}
}
const spells=[
 ['thorns','Rừng Gai Thức Giấc','Thoát khỏi ba vệt gai đang giao nhau.'],
 ['bound','Gạc Xé Trăng','Né cú nhảy rồi bước vào tâm vòng gai.'],
 ['tide','Triều Ngược','Cắt ngang hai con sóng lệch nhịp.'],
 ['souls','Đò Chở Vong','Lách giữa hai luồng ma trơi từ hai bờ.'],
 ['siege','Cổng Thành Đổ','Chạy ngang đường khiên húc.'],
 ['quake','Đá Táng Quân','Tránh tâm địa chấn rồi né hai bên.'],
 ['venom','Vũ Khúc Nọc Xanh','Bước ra khỏi dải độc xoắn.'],
 ['coil','Vòng Siết Đáy Hồ','Rời vòng trong trước khi nọc khép lại.'],
 ['cross','Thập Tự Đỏ','Chạy chéo rồi đổi hướng tránh chữ X.'],
 ['bells','Lễ Cầu Hồn','Né từng tiếng chuông dọc đường đi.'],
 ['crystal','Lồng Pha Lê','Lách qua khe giữa các cột băng.'],
 ['blizzard','Bão Tuyết Mù','Băng qua vệt tuyết trước khi nó đổi trục.'],
 ['forge','Đe Trời Sập','Lùi khỏi búa rồi tránh lửa bắn ngang.'],
 ['bolt','Lưới Lôi Đình','Rời đường sét song song và đổi làn.'],
 ['flight','Bóng Quạ Bổ Nhào','Né đường bay, đề phòng cú quặt về.'],
 ['talons','Móng Vuốt Đêm','Né ba vết cào chéo sân.'],
 ['breath','Hỏa Tức Tận Thế','Vòng ra sau đầu rồng trước khi lửa quét.'],
 ['meteor','Mưa Tro Sao','Đổi hướng sau mỗi thiên thạch.'],
 ['throne','Phán Quyết Vương Quyền','Bước khỏi tâm kiếm rồi chạy qua hai vòng.'],
 ['eclipse','Nhật Thực Đen','Tránh kiếm quét và sóng tối chéo góc.']
];
function patterns(e,id){
 const v=e.world.design,p=[v.G02.stag,v.G02.ferry,v.G02.stone,v.G02.serpent,v.G02.abbot,v.S02.queen,v.S02.smith,v.S02.raven,v.S02.dragon,v.S02.king][id-1];
 let a=spells.slice(id*2-2,id*2);return a[0][0]===p?a:a.reverse()
}
function bossHP(w,d,mode="normal"){return Math.round(d.hp*difficultyHP(mode)*(100+ +w.design.S01.vitality)/100)}
const COMBO_NAMES=['Rễ truy đuổi','Dòng hồi lưu','Kẹp cửa thành','Nọc vờn chân','Thánh ấn đôi','Băng vỡ','Búa dội','Ảnh quạ','Hố dung nham','Kiếm phán xét'];
function special(e,m){
 const card=patterns(e,m.id)[m.casts%2],name=card[0],h=e.hero,o={x:m.x,y:m.y},p={x:h.x,y:h.y},a=Math.atan2(h.y-m.y,h.x-m.x),warn=+e.world.design.S01.warning+85-45*m.stage,hit=m.hit*(1.06+.035*m.stage);
 const point=(p,a,r)=>({x:p.x+r*Math.cos(a),y:p.y+r*Math.sin(a)});
 const tag=(center,r,delay=0,slow=false,angle=null,length=0)=>{
  let time=warn+delay;
  e.zones.push({...center,r,t:time,max:time,n:hit,slow,angle,length,royal:true,source:name})
 };
 const line=(p,a,r=30,t=0,len=740,slow=false)=>tag(p,r,t,slow,a,len);
 const crown=(q,n,r,b,delay,spin=0,slow=false)=>{for(let i=0;i<n;i++)tag(point(q,spin+i*TAU/n,r),b,delay,slow)};
 let c=m.cast={name,label:card[1],hint:card[2],t:0,warn,origin:o,aim:a,target:p,hops:[],waves:[],duration:warn+720};
 function leap(dest,delay,duration,lift,bend=0){
  let end={x:clamp(dest.x,94,W-94),y:clamp(dest.y,140,H-75)};
  c.hops.push({from:c.hops.at(-1)?.to||o,to:end,start:warn+delay-duration,duration,lift,bend});
  c.duration=Math.max(c.duration,warn+delay+430);return end
 }
 function burst(n,t=0,angle=a,fan=TAU,speed=1,q=null){
  c.waves.push({n,time:warn+t,angle,fan,speed,q});c.duration=Math.max(c.duration,warn+t+400)
 }
 m.aim=a;m.casts++;m.moves=0;
 switch(name){
  case 'thorns':for(let i=-1;i<=1;i++)line(point(p,a+Math.PI/2,95*i),a+i*.3,23,Math.abs(i)*370,310,true);break;
  case 'bound':{let dest=leap(p,0,500,75);tag(dest,102);crown(dest,7,161,56,540,.2);break}
  case 'tide':for(let i=-1;i<=1;i++)line(point(p,0,i*160),Math.PI/2,50,(i+1)*310,680,true);break;
  case 'souls':for(let i of [-1,1]){let q={x:p.x+275*i,y:p.y};tag(q,45,0);burst(7,i===1?300:0,i>0?Math.PI:0,1.82,1.1,q)}break;
  case 'siege':{let dest=leap(point(p,a,95),0,320,9);line({x:(o.x+dest.x)/2,y:(o.y+dest.y)/2},a,51,0,dist(o,dest)/2);tag(dest,128,420);break}
  case 'quake':tag(p,105);for(let i of [-1,1])tag(point(p,0,i*162),95,460);burst(9,220);break;
  case 'venom':for(let i=0;i<10;i++)tag(point(p,a+i*.83,22*i),64,100*i,true);break;
  case 'coil':crown(p,8,175,61,0,a,true);crown(p,5,68,70,630,a,true);break;
  case 'cross':for(let i=0;i<4;i++)line(p,(i%2)*Math.PI/2+(i>1?.785:0),30,i>1?650:0);break;
  case 'bells':for(let i=0;i<4;i++)tag(point(p,a,i*92-80),78,i*285);burst(10,315);break;
  case 'crystal':crown(p,6,159,53,0,0,true);tag(p,113,540,true);burst(12,550);break;
  case 'blizzard':for(let i=-1;i<2;i++){line(point(p,0,i*173),1.571,24,0,700,true);line(point(p,1.571,i*155),0,28,600,1110,true)}break;
  case 'forge':{let dest=leap(p,0,460,61);tag(dest,135);burst(12,120,a);burst(10,460,a+.23);break}
  case 'bolt':for(let i=0;i<5;i++)line(point(p,a+1.571,(i-2)*109),a,26,i%2?550:0);break;
  case 'flight':{let dest=leap(point(p,a,170),0,480,90,36);line(p,a,53);leap(o,610,450,50,-39);line(p,a-.15,54,610);tag(dest,80,280);break}
  case 'talons':for(let i=-1;i<=1;i++)line(point(p,a+1.571,i*119),a-.52,31,(i+1)*205,345);burst(7,400,a,1.73);break;
  case 'breath':for(let i=-2;i<=2;i++){let d=a+i*.28;line(point(o,d,275),d,32,(i+2)*165,275);burst(4,(i+2)*165,d,.36,1.15)}break;
  case 'meteor':for(let i=0;i<7;i++)tag(point(p,2.4*i,84*Math.sqrt(i)),79,i*174);burst(12,300);break;
  case 'throne':tag(p,100);crown(p,6,150,58,380);crown(p,12,244,60,790);burst(8,350);break;
  case 'eclipse':for(let i=0;i<4;i++){line(p,a+Math.PI/4*i,28,i*248);burst(6,i*248,a+.27*i,TAU,.84+i*.09)}break
 }
 // The second phase reads where the player dodged and signals a new
 // chapter-specific counter. No damage is applied before its own warning.
 if(m.stage>1){
  c.combo=COMBO_NAMES[m.id-1];c.comboStart=warn+(m.id===8?610:125);
  c.comboTime=c.comboStart+(m.stage===3?610:745);
  c.duration=Math.max(c.duration,c.comboTime+285)
 }
 if(m.stage>2)tag(o,116,760,true)
}
function bossCounter(e,m,c){
 const h=e.hero,a=Math.atan2(h.y-m.y,h.x-m.x),p={x:h.x,y:h.y};
 const tag=(q,r,delay=0,slow=false,angle=null,length=0)=>{
  let t=c.comboTime-c.comboStart+delay;
  e.zones.push({x:q.x,y:q.y,r,t,max:t,n:m.hit*.92,slow,angle,length,royal:true,source:c.combo})
 };
 const at=(r,b=a)=>({x:p.x+Math.cos(b)*r,y:p.y+Math.sin(b)*r});
 const lane=(q,b,r,delay=0)=>tag(q,r,delay,false,b,580);
 const wave=(n,angle,fan,speed,delay=0)=>c.waves.push({n,time:c.comboTime+delay,angle,fan,speed});
 c.counterTarget=p;m.aim=a;
 switch(m.id){
  case 1:tag(p,82,0,true);tag(at(114),52,175,true);break;
  case 2:lane(p,a+Math.PI/2,44);wave(4,a,1.55,.83);break;
  case 3:for(let j of [-1,1])lane(at(98*j,a+Math.PI/2),a,46);break;
  case 4:for(let j=0;j<3;j++)tag(at(66,a+TAU*j/3),54,j*90,true);break;
  case 5:tag({x:W-p.x,y:H-p.y},88);tag(p,85,135);break;
  case 6:tag(p,109,0,true);wave(9,a+.3,TAU,1.19);break;
  case 7:lane(p,a,42);lane(p,a+Math.PI/2,28,220);break;
  case 8:lane(p,a-.35,36);wave(5,a-.2,1.4,1.3);break;
  case 9:tag(p,112);for(let j of [-1,1])tag(at(158,a+j*1.45),82,164);break;
  case 10:lane(p,a+.67,34);lane(p,a-.67,34,160);wave(7,a-.19,TAU,1.13);break
 }
 if(m.stage===3)wave(6,a+.2,TAU,.88,195);
 event(e,m,'ring',78,c.combo);
 // A recovery step is tangent to the escape route. Keep the boss visible
 // and avoid colliding with the final movement of the preceding attack.
 const d=m.casts%2?1:-1,side=a+d*Math.PI/2;
 const to={x:clamp(m.x+Math.cos(side)*88,94,W-94),y:clamp(m.y+Math.sin(side)*88,142,H-75)};
 c.hops.push({from:{x:m.x,y:m.y},to,start:c.comboStart,duration:c.comboTime-c.comboStart,
  lift:[7,12,1,9,3,18,4,39,17,9][m.id-1],bend:18*d})
}
function casting(e,m,dt){
 let c=m.cast;if(!c)return false;
 c.t+=dt;
 for(let hop of c.hops){
  if(c.t<hop.start||hop.done)continue;
  let q=clamp((c.t-hop.start)/hop.duration,0,1),u=q*q*(3-2*q),z=Math.sin(q*Math.PI);
  let x=hop.from.x+(hop.to.x-hop.from.x)*u-Math.sin(c.aim)*z*hop.bend,y=hop.from.y+(hop.to.y-hop.from.y)*u+Math.cos(c.aim)*z*hop.bend;
  move(e,m,x-m.x,y-m.y,true);m.lift=z*hop.lift;hop.done=q>=1;
  if(hop.done)event(e,m,'pulse',102)
 }
 if(c.combo&&!c.counterTarget&&c.t>=c.comboStart)bossCounter(e,m,c);
 for(let b of c.waves)if(c.t>=b.time&&!b.done){b.done=true;volley(e,{...m,...b.q,aim:b.angle},b.n,b.fan,0,b.speed)}
 if(c.t>=c.duration){m.cast=null;m.lift=0;m.cool=260;m.wind=0}
 return true
}
function inside(z,h){
 const pad=Math.round((h.r||17)*.65);
 if(z.angle==null)return dist(z,h)<=z.r+pad;
 let a=z.angle,x=h.x-z.x,y=h.y-z.y;
 return Math.abs(x*Math.cos(a)+y*Math.sin(a))<=z.length+pad&&Math.abs(y*Math.cos(a)-x*Math.sin(a))<=z.r+pad
}

if(typeof register17==='function')register17({
 'Mũi thương Gạc Ngọc':'Jade Antler Spear',
 'Lao Đưa Đò':'Ferryman’s Javelin',
 'Kiếm Giữ Thành':'Citadel Sword',
 'Nanh Sóng Lục':'Green Tide Fang',
 'Bút Kiếm Đỏ':'Crimson Quillblade',
 'Thương Sao Băng':'Falling Star Spear',
 'Búa Gọi Sấm':'Thunder Hammer',
 'Kiếm Lông Quạ':'Raven Feather Sword',
 'Rìu Nanh Rồng':'Dragonfang Axe',
 'Kiếm Của Vô Danh':'Sword of the Nameless',
 'Lá Rừng Thánh':'Sacred Grove Leaf',
 'Đèn Gọi Bóng':'Spirit Lantern',
 'Khiên Thợ Nề':'Mason’s Shield',
 'Vỏ Ốc Thì Thầm':'Whispering Shell',
 'Ấn Son Tu Viện':'Abbey Seal',
 'Hoa Hồng Trong Băng':'Frozen Rose',
 'Găng Tay Lò Sấm':'Stormforge Gauntlet',
 'Trâm Đầu Quạ':'Raven Brooch',
 'Trứng Phượng Hoàng':'Phoenix Egg',
 'Vương Miện Vỡ':'Broken Crown',
 'Mảnh chuông':'Bell Shard',
 'Quặng sao':'Star Ore',
 'I mở túi':'Press I for inventory',
 'Lên cấp ':'Level up ',
 'Rừng Gai Thức Giấc':'Waking Thorns',
 'Thoát khỏi ba vệt gai đang giao nhau.':'Get clear of the three crossing rows of thorns.',
 'Gạc Xé Trăng':'Moonbreaker Antlers',
 'Né cú nhảy rồi bước vào tâm vòng gai.':'Dodge the leap, then step inside the thorn ring.',
 'Triều Ngược':'Riptide',
 'Cắt ngang hai con sóng lệch nhịp.':'Cross the waves one at a time.',
 'Đò Chở Vong':'Ferry of Souls',
 'Lách giữa hai luồng ma trơi từ hai bờ.':'Weave between the wisps from both banks.',
 'Cổng Thành Đổ':'Fallen Gate',
 'Chạy ngang đường khiên húc.':'Sidestep the shield charge.',
 'Đá Táng Quân':'Stone Burial',
 'Tránh tâm địa chấn rồi né hai bên.':'Leave the epicenter, then dodge the side impacts.',
 'Vũ Khúc Nọc Xanh':'Venom Dance',
 'Bước ra khỏi dải độc xoắn.':'Step clear of the venom spiral.',
 'Vòng Siết Đáy Hồ':'Deep Coil',
 'Rời vòng trong trước khi nọc khép lại.':'Leave the inner ring before the venom closes in.',
 'Thập Tự Đỏ':'Crimson Cross',
 'Chạy chéo rồi đổi hướng tránh chữ X.':'Run diagonally, then turn to avoid the X.',
 'Lễ Cầu Hồn':'Requiem',
 'Né từng tiếng chuông dọc đường đi.':'Dodge each toll as you move.',
 'Lồng Pha Lê':'Crystal Cage',
 'Lách qua khe giữa các cột băng.':'Slip between the ice pillars.',
 'Bão Tuyết Mù':'Whiteout',
 'Băng qua vệt tuyết trước khi nó đổi trục.':'Cross the snow before it shifts direction.',
 'Đe Trời Sập':'Falling Anvil',
 'Lùi khỏi búa rồi tránh lửa bắn ngang.':'Back away from the hammer, then dodge the flames.',
 'Lưới Lôi Đình':'Lightning Grid',
 'Rời đường sét song song và đổi làn.':'Dodge the parallel bolts, then switch lanes.',
 'Bóng Quạ Bổ Nhào':'Raven Dive',
 'Né đường bay, đề phòng cú quặt về.':'Dodge the dive and watch for the return pass.',
 'Móng Vuốt Đêm':'Night Talons',
 'Né ba vết cào chéo sân.':'Dodge three diagonal claw strikes.',
 'Hỏa Tức Tận Thế':'Doomfire Breath',
 'Vòng ra sau đầu rồng trước khi lửa quét.':'Get behind the dragon before the flames sweep past.',
 'Mưa Tro Sao':'Starfall',
 'Đổi hướng sau mỗi thiên thạch.':'Change direction after each meteor.',
 'Phán Quyết Vương Quyền':'Royal Judgment',
 'Bước khỏi tâm kiếm rồi chạy qua hai vòng.':'Leave the center, then run through both rings.',
 'Nhật Thực Đen':'Dark Eclipse',
 'Tránh kiếm quét và sóng tối chéo góc.':'Evade the sword sweep and diagonal shadow waves.',
 'Rễ truy đuổi':'Chasing Roots',
 'Dòng hồi lưu':'Undertow',
 'Kẹp cửa thành':'Closing Gates',
 'Nọc vờn chân':'Creeping Venom',
 'Thánh ấn đôi':'Twin Seals',
 'Băng vỡ':'Shattered Ice',
 'Búa dội':'Hammer Echo',
 'Ảnh quạ':'Raven Shadow',
 'Hố dung nham':'Lava Pit',
 'Kiếm phán xét':'Sword of Judgment'
});
