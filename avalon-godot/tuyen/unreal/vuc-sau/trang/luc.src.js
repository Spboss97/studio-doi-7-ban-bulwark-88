// Live forces on the lord of the deep: strike, hold and pull, look, current. They lie on top of whatever move is playing.
// A blow F at p turns every joint above it by (p-joint)xF over the mass that hangs from that joint; what hangs below is left behind, so it whips; planted feet stay where the move put them.
import * as T from 'three'
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion(),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),ease=x=>{x=clamp(x,0,1);return x*x*(3-2*x)},D=Math.PI/180
export function makeForces({nodes:o,model,scene,camera,canvas,orbit,ui}){
 const J=new Map(),list=[],pos=k=>V().setFromMatrixPosition(o[k].matrixWorld),turn=k=>Q().setFromRotationMatrix(o[k].matrixWorld),S=['_L','_R']
 const add=(k,up,kind,hz,z,limit,mass)=>{if(!o[k])throw Error('Thiếu xương '+k);let b={k,up:J.get(up)||null,kind,w:hz*2*Math.PI,z,limit:limit*D,mass,kids:[],x:V(),v:V(),want:V(),n:o[k]};J.set(k,b);list.push(b);if(b.up)b.up.kids.push(b)}
 add('Pelvis',null,'body',2.0,.40,8,190);add('Spine','Pelvis','body',2.3,.42,9,90);add('Chest','Spine','body',2.4,.42,9,130)
 add('Neck','Chest','neck',2.6,.36,16,8);add('Head','Neck','neck',2.9,.34,20,34);add('Jaw','Head','jaw',3.6,.28,17,1.5)
 for(const s of S){add('Clavicle'+s,'Chest','arm',2.8,.40,7,14);add('UpperArm'+s,'Clavicle'+s,'arm',2.2,.34,20,30);add('Forearm'+s,'UpperArm'+s,'arm',2.6,.32,16,24);add('Hand'+s,'Forearm'+s,'arm',3.2,.30,18,9)}
 const chain=(name,end,n,up,kind,hz,limit,mass=1.2)=>{for(let i=0;i<n;i++)add(name+i+end,i?name+(i-1)+end:up,kind,hz+.05*i,.24,limit*(i?1:.6),mass)}
 for(const k of ['Front','Rear'])for(let c=0;c<5;c++)chain(k+c,'',4,'Pelvis','cloth',1.4,8,.7)
 add('Tabard','Pelvis','cloth',2.2,.2,9,5)
 for(const s of S){for(const [k,n] of [['A',6],['B',6],['C',6],['D',4]])chain('Tent'+k,s,n,'Head','hair',1.7,14)
  add('Wing'+s,'Chest','wing',2.0,.24,14,9);for(let i=0;i<7;i++)chain('Rib'+i,s,3,'Wing'+s,'wing',2.3,9,.6)
  for(const k of 'FSB'){add('Tasset'+k+'0'+s,'Pelvis','pendant',2.6,.22,9,4);add('Tasset'+k+'1'+s,'Tasset'+k+'0'+s,'pendant',3,.22,8,3)}}
 const slide={x:V(),v:V(),w:2*Math.PI*1.9,z:.40,limit:.17,mass:520}
 const legs=S.map(s=>({c:['Thigh'+s,'Calf'+s,'Foot'+s],knee:'Knee'+s,rest:0}));model.updateMatrixWorld(true);for(const l of legs)l.rest=pos(l.c[2]).y
 const touched=[...new Set([...list.map(b=>b.k),...legs.flatMap(l=>[...l.c,l.knee]),...S.map(s=>'Elbow'+s)])].map(k=>({n:o[k],p:V(),q:Q()}))
 // where a pointer can meet him: rounded bones
 const caps=[['Neck','Head',.24,'Neck'],['Chest','Neck',.40,'Chest'],['Spine','Chest',.36,'Spine'],['Pelvis','Spine',.40,'Pelvis'],['Tabard','Front23',.16,'Front22'],['Rear20','Rear23',.24,'Rear22']]
 for(const s of S){caps.push(['Pauldron'+s,'UpperArm'+s,.32,'UpperArm'+s],['UpperArm'+s,'Forearm'+s,.17,'UpperArm'+s],['Forearm'+s,'Hand'+s,.17,'Forearm'+s],['Hand'+s,'Middle2'+s,.13,'Hand'+s],['Thigh'+s,'Calf'+s,.23,'Pelvis'],['Calf'+s,'Foot'+s,.17,'Pelvis'],['Foot'+s,'Toe'+s,.15,'Pelvis'])
  for(const k of 'ABC')caps.push(['Tent'+k+'0'+s,'Tent'+k+'3'+s,.07,'Tent'+k+'2'+s],['Tent'+k+'3'+s,'Tent'+k+'5'+s,.05,'Tent'+k+'4'+s]);for(let i=0;i<7;i++)caps.push(['Rib'+i+'0'+s,'Rib'+i+'2'+s,.10,'Rib'+i+'1'+s])}
 const caster=new T.Raycaster();function ray(e){const b=canvas.getBoundingClientRect();caster.setFromCamera({x:2*(e.clientX-b.left)/b.width-1,y:1-2*(e.clientY-b.top)/b.height},camera);return caster.ray}
 function pick(r){
  let best=1e9,hit=null;const see=(p,k)=>{const z=p.distanceTo(r.origin);if(z<best){best=z;hit={k,p}}}
  const top=pos('Head');for(const [a,b,rad,k] of [[top,o.Head.localToWorld(V(0,.18,.04)),.30,'Head'],...caps.map(c=>[pos(c[0]),pos(c[1]),c[2],c[3]])]){const p=V(),d=r.distanceSqToSegment(a,b,p);if(d<rad*rad)see(p.addScaledVector(r.direction,-Math.sqrt(rad*rad-d)),k)}
  return hit
 }
 const names={body:'Thân',neck:'Đầu',jaw:'Miệng',arm:'Tay',cloth:'Vải',hair:'Xúc tu',pendant:'Giáp hông',wing:'Cánh vây'};let mark=0,lastHit=''
 function weigh(){for(const b of list){b.c=pos(b.k);b.q=turn(b.k);b.m=b.mass;b.s=b.c.clone().multiplyScalar(b.mass);b.sq=b.c.lengthSq()*b.mass}for(let i=list.length-1;i>0;i--){const b=list[i],u=b.up;if(u){u.m+=b.m;u.s.add(b.s);u.sq+=b.sq}}for(const b of list)b.I=Math.max(b.sq-2*b.s.dot(b.c)+b.m*b.c.lengthSq(),0)+b.mass*.05}
 function force(k,p,F){      // F: a push in kg m/s
  weigh();let b=J.get(k);if(!b)return
  for(;b;b=b.up){
   const r=p.clone().sub(b.c);if(r.length()<.08)r.addScaledVector(V(0,.12,.12),1);const w=r.cross(F).divideScalar(b.I+(b.kind==='body'?30:0)),l=w.length(),m=b.w*b.limit*2.4;if(l>m)w.multiplyScalar(m/l)
   b.v.add(w.clone().applyQuaternion(b.q.clone().invert()));for(const c of b.kids)if(c.kind!=='jaw')c.v.addScaledVector(w.clone().applyQuaternion(c.q.clone().invert()),c.kind==='body'?-.42:-.8)
  }
  slide.v.addScaledVector(F,1/slide.mass)
 }
 const ring=new T.Mesh(new T.RingGeometry(.84,1,48),new T.MeshBasicMaterial({color:0x9ffff0,transparent:true,depthTest:false,side:T.DoubleSide}));ring.renderOrder=15;ring.visible=false;scene.add(ring)
 const cord=new T.Line(new T.BufferGeometry().setFromPoints([V(),V()]),new T.LineBasicMaterial({color:0x82e5d5,transparent:true,depthTest:false}));cord.visible=false;cord.renderOrder=14;cord.frustumCulled=false;scene.add(cord)
 function show(k,p){mark=.45;ring.position.copy(p);lastHit=k;ui.target(names[J.get(k).kind]+' · '+k)}
 function strike(k,p,dir){const f=ui.force();show(k,p);force(k,p,dir.clone().normalize().multiplyScalar(420*f));J.get('Jaw').v.x+=(/Head|Neck|Jaw/.test(k)?3.4:1.8)*Math.min(f,1.4)}
 function kick(k){const p=pos(k),s=k.endsWith('_L')?-1:k.endsWith('_R')?1:Math.random()<.5?1:-1;strike(k,p.add(V(-.06*s,.14,.08)),V(s*.8,-.1,-.75))}
 let mode='strike',down=null,hold=null,aim=null,clock=0,left=0
 function setMode(m){mode=m;hold=null;aim=null;canvas.style.cursor=m==='pull'?'grab':m==='look'?'crosshair':''}
 canvas.addEventListener('pointerdown',e=>{if(e.button)return;down=[e.clientX,e.clientY];if(mode!=='pull')return;const h=pick(ray(e));if(!h)return;orbit.enabled=false;hold={k:h.k,on:o[h.k].worldToLocal(h.p.clone()),to:h.p.clone(),plane:new T.Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(V()),h.p)};show(h.k,h.p);canvas.style.cursor='grabbing'},true)
 canvas.addEventListener('pointermove',e=>{if(hold)ray(e).intersectPlane(hold.plane,hold.to);if(mode==='look'&&!e.buttons){const r=ray(e),h=pos('Head'),n=camera.position.clone().sub(h).normalize();aim=r.intersectPlane(new T.Plane().setFromNormalAndCoplanarPoint(n,h.addScaledVector(n,2)),V())||aim}})
 const free=()=>{if(hold){hold=null;orbit.enabled=true;canvas.style.cursor='grab'}down=null}
 canvas.addEventListener('pointerup',e=>{if(mode==='strike'&&down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<6){const r=ray(e),h=pick(r);if(h)strike(h.k,h.p,r.direction)}free()});canvas.addEventListener('pointercancel',free);canvas.addEventListener('pointerleave',()=>{aim=null})
 const soft={cloth:1,hair:1,pendant:1,wing:1},stiff={cloth:46,hair:40,wing:24,neck:26,arm:16,body:18}
 function step(dt){
  clock+=dt;const damp=ui.damp(),wind=ui.wind(),gust=wind*(1+.45*Math.sin(2.1*clock)+.3*Math.sin(5.3*clock+1))
  for(const b of list){
   const c=V();if(b.up&&b.kind!=='body'&&b.up.kind===b.kind)c.add(b.up.x).sub(b.x);for(const q of b.kids)if(q.kind===b.kind)c.add(q.x).sub(b.x);b.a=c.multiplyScalar(stiff[b.kind]||0).addScaledVector(b.want.clone().sub(b.x),b.w*b.w)
   if(wind&&soft[b.kind]){const i=+(b.k.match(/(\d)(_[LR])?$/)||[0,0])[1],f=gust*(1+.5*Math.sin(4.3*clock-i*.7+b.k.charCodeAt(b.k.length-2)));b.a.addScaledVector(V(b.kind==='pendant'?.1*f:.9*f,0,.75*f).applyQuaternion(b.turned||(b.turned=Q())),{hair:11,wing:4,pendant:1.5,cloth:7}[b.kind])}
  }
  for(const b of list){b.v.addScaledVector(b.a,dt).multiplyScalar(1/(1+2*b.z*damp*b.w*dt));b.x.addScaledVector(b.v,dt);const l=b.x.length();if(l>b.limit){b.x.multiplyScalar(b.limit/l);const n=b.x.clone().normalize();b.v.addScaledVector(n,-Math.max(0,b.v.dot(n)))}}
  const s=slide;s.v.addScaledVector(s.x,-s.w*s.w*dt).multiplyScalar(1/(1+2*s.z*damp*s.w*dt));s.x.addScaledVector(s.v,dt);if(s.x.length()>s.limit){s.x.setLength(s.limit);s.v.multiplyScalar(.5)}if(s.x.y>.03){s.x.y=.03;s.v.y=Math.min(0,s.v.y)}
 }
 function look(){
  for(const b of list)b.want.setScalar(0);if(!aim||mode!=='look')return
  const d=aim.clone().sub(pos('Head')).normalize().applyQuaternion(turn('Head').invert()),y=clamp(Math.atan2(d.x,d.z),-1.3,1.3),p=clamp(-Math.asin(clamp(d.y,-1,1)),-.8,.8);for(const [k,w] of [['Chest',.10],['Neck',.26],['Head',.34]])J.get(k).want.set(p*w,y*w,0)
 }
 const quiet=()=>slide.x.lengthSq()+slide.v.lengthSq()<1e-9&&list.every(b=>b.x.lengthSq()+b.v.lengthSq()*.01+b.want.lengthSq()<1e-9)
 function spin(k,dq){const n=o[k],P=Q().setFromRotationMatrix(n.parent.matrixWorld);n.quaternion.premultiply(P.clone().invert().multiply(dq).multiply(P)).normalize();n.updateWorldMatrix(false,true)}
 let gap=0,moving=0,posed=false
 function apply(dt){      // after the move has posed the bones and before the picture
  for(const t of touched){t.p.copy(t.n.position);t.q.copy(t.n.quaternion)}posed=true;model.updateMatrixWorld(true);look();if(ring.visible=mark>0){mark-=dt;ring.quaternion.copy(camera.quaternion);ring.scale.setScalar(.05+(.45-mark)*.55);ring.material.opacity=clamp(mark*2.2,0,1)}
  gap=0;moving=0;left+=Math.min(dt,.1);const n=Math.floor(left*120);left-=n/120;if(!hold&&!ui.wind()&&quiet()){cord.visible=false;ui.moving(0);return}
  for(const b of list)if(soft[b.kind])b.turned=turn(b.k).invert()
  const feet=legs.map(l=>({l,p:pos(l.c[2]),q:turn(l.c[2])})),low=ends.map(e=>endOf(e).y),half=halves.map(h=>o[h[0]].quaternion.clone().invert().multiply(Q().slerp(o[h[1]].quaternion,.5)))
  const lay=()=>{pose(feet,low);halves.forEach((h,i)=>{o[h[0]].quaternion.copy(Q().slerp(o[h[1]].quaternion,.5).multiply(half[i].clone().invert()));o[h[0]].updateWorldMatrix(false,true)})}
  lay();cord.visible=!!hold
  if(hold){const a=o[hold.k].localToWorld(hold.on.clone()),f=hold.to.clone().sub(a).clampLength(0,.7);cord.geometry.setFromPoints([a,hold.to]);if(n)force(hold.k,a,f.multiplyScalar((soft[J.get(hold.k).kind]?260:6400)*ui.force()*n/120))}
  if(n){for(let i=0;i<n;i++)step(1/120);back();posed=true;model.updateMatrixWorld(true);lay()}
  ui.moving(moving)
 }
 const halves=S.flatMap(s=>[['Elbow'+s,'Forearm'+s],['Knee'+s,'Calf'+s]])      // cups that ride half way round their joint
 function back(){if(!posed)return;posed=false;for(const t of touched){t.n.position.copy(t.p);t.n.quaternion.copy(t.q)}}
 const ends=list.filter(b=>['cloth','hair'].includes(b.kind)&&b.k!=='Tabard').map(b=>{const c=b.kids[0];return {k:b.k,kid:c&&c.k,tip:c?null:b.n.position.clone(),r:.03}}),endOf=e=>e.kid?pos(e.kid):o[e.k].localToWorld(e.tip.clone())
 function floor(low){ends.forEach((e,i)=>{const r=Math.min(e.r,low[i]),q=endOf(e);if(q.y>=r)return;const a=pos(e.k),d=q.sub(a),l=d.length();d.divideScalar(l);const w=Math.asin(clamp((r-a.y)/l,-1,.95))-Math.asin(clamp(d.y,-1,1));if(w>0)spin(e.k,Q().setFromAxisAngle(d.cross(V(0,1,0)).normalize(),w))})}
 function pose(feet,low){
  const inv=Q().setFromRotationMatrix(o.Pelvis.parent.matrixWorld).invert();o.Pelvis.position.add(slide.x.clone().applyQuaternion(inv));moving=0
  for(const b of list){const a=b.x.length();if(a>1e-6){moving+=a>.002;b.n.quaternion.multiply(Q().setFromAxisAngle(b.x.clone().divideScalar(a),a))}}
  model.updateMatrixWorld(true);floor(low)
  if(ui.pin()){const grip=f=>1-ease((f.p.y-f.l.rest-.05)/.2)
   for(let i=0;i<4;i++){let most=.0003,mv=null;for(const f of feet){const g=grip(f);if(g<.99)continue;const [h,k,w]=f.l.c,a=pos(h),e=pos(k),c=pos(w),d=f.p.clone().sub(a),x=d.length()-(e.distanceTo(a)+e.distanceTo(c))*.9988;if(x>most){most=x;mv=d.setLength(x)}}if(!mv)break;o.Pelvis.position.add(mv.applyQuaternion(inv));o.Pelvis.updateWorldMatrix(false,true)}      // the body gives way before a planted foot does
   for(const f of feet){const g=grip(f);if(g<=0)continue;const [h,k,w]=f.l.c,a=pos(h),e=pos(k),c=pos(w),to=c.clone().lerp(f.p,g),r1=e.distanceTo(a),r2=e.distanceTo(c),u=to.clone().sub(a),d=clamp(u.length(),Math.abs(r1-r2)+.01,r1+r2-.0002);u.normalize();const side=e.clone().sub(a);side.addScaledVector(u,-side.dot(u)).normalize();const x=(d*d+r1*r1-r2*r2)/(2*d),y=Math.sqrt(Math.max(0,r1*r1-x*x)),ne=u.clone().multiplyScalar(x).addScaledVector(side,y);spin(h,Q().setFromUnitVectors(e.sub(a).normalize(),ne.normalize()));e.copy(pos(k));spin(k,Q().setFromUnitVectors(pos(w).sub(e).normalize(),to.clone().sub(e).normalize()));spin(w,turn(w).slerp(f.q,g).multiply(turn(w).invert()));if(g>.99)gap=Math.max(gap,pos(w).distanceTo(f.p))}
  }
 }
 function reset(){back();for(const b of [...list,slide]){b.x.setScalar(0);b.v.setScalar(0)}hold=null;aim=null;mark=0;ring.visible=cord.visible=false;left=0;orbit.enabled=true}
 return {apply,back,reset,kick,setMode,pick:e=>pick(ray(e)),stats:()=>({hit:lastHit,gap,moving,full:Math.max(...list.filter(b=>!soft[b.kind]).map(b=>b.x.length()/b.limit)),soft:Math.max(...list.filter(b=>soft[b.kind]).map(b=>b.x.length()/b.limit)),slide:slide.x.length(),ok:[...list,slide].every(b=>Number.isFinite(b.x.length()+b.v.length()))})}
}
