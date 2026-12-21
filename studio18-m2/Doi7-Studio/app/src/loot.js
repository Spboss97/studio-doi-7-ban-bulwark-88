// The seed belongs to the map. Each first kill has two independent draws.
// Enemy movement, retries and save restoration never advance a loot stream.
const LOOT_RADIUS=85;
const LOOT_ODDS={orb:12,herb:5};
register17({'Đầy máu':'HP full'});
function lootChance(k,id,kind,world=DEFAULT){
 const seed=world.maps[k-1].seed;
 let x=seed^Math.imul(k,0x9e3779b1)^Math.imul(id+1,0x85ebca77)^(kind==='orb'?0x42f012b1:0x37a141ab);
 x=Math.imul(x^(x>>>16),0x7feb352d);
 x=Math.imul(x^(x>>>15),0x846ca68b);
 return ((x^(x>>>16))>>>0)*100/4294967296
}
function lootKinds(k,id,world=DEFAULT){
 return ['orb','herb'].filter(kind=>lootChance(k,id,kind,world)<LOOT_ODDS[kind])
}
function lootDrops(s,k,r=s.history[k],world=DEFAULT){
 const tally={orb:0,herb:0};
 for(let i=0;i<MOB_COUNT;i++)if(r.seen[i]){
  if(lootChance(k,i,'orb',world)<LOOT_ODDS.orb)tally.orb++;
  if(lootChance(k,i,'herb',world)<LOOT_ODDS.herb)tally.herb++
 }
 return tally
}
function validLoot(s,k,r,world=DEFAULT){
 if(!Number.isSafeInteger(r.xp)||r.xp<0||r.xp>r.first||
    !Array.isArray(r.bonus)||r.bonus.length>2*r.first||r.first===MOB_COUNT&&r.bonus.length)return false;
 const ids=new Set();
 let accounted=r.xp;
 for(const p of r.bonus){
  if(!p||!Number.isSafeInteger(p.id)||p.id<0||p.id>=MOB_COUNT||!r.seen[p.id]||
     !Number.isFinite(p.x)||!Number.isFinite(p.y)||p.x<0||p.x>FIELD_W||p.y<0||p.y>FIELD_H||
     !lootKinds(k,p.id,world).includes(p.kind))return false;
  const token=p.id*2+(p.kind==='herb'?1:0);
  if(ids.has(token))return false;
  ids.add(token);
  if(p.kind==='orb')accounted++
 }
 return accounted===lootDrops(s,k,r,world).orb
}
function lootRoll(e,m){
 const k=e.def.id,id=m.i;
 if(m.boss||!e.rec.seen[id])return;
 const kinds=lootKinds(k,id,e.world);
 for(const kind of kinds){
  const side=kinds.length===1?0:kind==='orb'?-1:1;
  e.rec.bonus.push({...safeDropPos(e,m.x+17*side,m.y+10*side),id,kind})
 }
}
function lootGrab(e,all=false){
 const r=e.rec,h=e.hero;
 if(!r.bonus.length)return false;
 let xp=false,keep=0;
 for(const p of r.bonus){
  if(!all&&(p.x-h.x)**2+(p.y-h.y)**2>LOOT_RADIUS**2){r.bonus[keep++]=p;continue}
  let msg;
  if(p.kind==='orb'){
   r.xp++;xp=true;msg='+1 XP'
  }else{
   const gain=Math.min(h.max-h.hp,Math.ceil(h.max*.04));
   h.hp+=gain;msg=gain?'+'+gain+' HP':tr('Đầy máu')
  }
  event(e,p,'heal',24,msg);
  e.fx.at(-1).pickup=p.kind;
  e.dirty=true
 }
 r.bonus.length=keep;
 return xp
}
