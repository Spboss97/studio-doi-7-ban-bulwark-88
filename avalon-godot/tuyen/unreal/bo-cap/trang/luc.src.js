// Live forces on the scorpion: strike, hold and pull, look. They lie on top of whatever move is playing.
// A blow F at p turns every joint above it by (p-joint)xF over the mass that hangs from that joint; what hangs below is left behind, so the tail whips; standing feet stay where the move put them.
import * as T from 'three'
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion(),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),ease=x=>{x=clamp(x,0,1);return x*x*(3-2*x)},D=Math.PI/180
export function makeForces({nodes:o,model,scene,camera,canvas,orbit,ui,info}){
 const J=new Map(),list=[],pos=k=>V().setFromMatrixPosition(o[k].matrixWorld),turn=k=>Q().setFromRotationMatrix(o[k].matrixWorld),S=['_L','_R']
 const add=(k,up,kind,hz,z,limit,mass)=>{if(!o[k])throw Error('Thiếu xương '+k);let b={k,up:J.get(up)||null,kind,w:hz*2*Math.PI,z,limit:limit*D,mass,kids:[],x:V(),v:V(),want:V(),n:o[k]};J.set(k,b);list.push(b);if(b.up)b.up.kids.push(b)}
 add('Body',null,'body',1.9,.42,7,900);for(let i=1;i<6;i++)add('Belly'+i,i>1?'Belly'+(i-1):'Body','belly',2.6,.42,3.5,120);for(let i=1;i<6;i++)add('Tail'+i,i>1?'Tail'+(i-1):'Belly5','tail',2.0+.08*i,.26,13,95-9*i);add('Telson','Tail5','tail',2.5,.26,14,55);add('Sting','Telson','tail',3,.3,8,9)
 for(const s of S){for(let i=1;i<5;i++)add('Arm'+i+s,i>1?'Arm'+(i-1)+s:'Body','arm',2.4,.34,8,40);add('Hand'+s,'Arm4'+s,'arm',2.6,.32,11,130);add('Claw'+s,'Hand'+s,'claw',4,.26,12,30);for(const k of ['Palp1','Palp2'])add(k+s,k==='Palp2'?'Palp1'+s:'Body','palp',3.6,.24,16,2);add('Fang'+s,'Body','palp',4,.3,9,3)}
 const slide={x:V(),v:V(),w:2*Math.PI*1.7,z:.42,limit:.24,mass:2100}
 const legs=S.flatMap(s=>[1,2,3,4].map(i=>({c:['Leg'+i+'_Coxa'+s,'Leg'+i+'_Tibia'+s,'Leg'+i+'_Ankle'+s],rest:0})));model.updateMatrixWorld(true);for(const l of legs)l.rest=pos(l.c[2]).y
 const touched=[...new Set([...list.map(b=>b.k),...legs.flatMap(l=>l.c)])].map(k=>({n:o[k],p:V(),q:Q()}))
 // where a pointer can meet him: rounded bones
 const caps=[['Body','Belly2',.62,'Body'],['Belly2','Belly5',.60,'Belly3'],['Belly5','Tail1',.52,'Belly5'],['Tail1','Tail2',.44,'Tail1'],['Tail2','Tail3',.42,'Tail2'],['Tail3','Tail4',.38,'Tail3'],['Tail4','Tail5',.34,'Tail4'],['Tail5','Telson',.32,'Tail5'],['Telson','Sting',.30,'Telson']]
 for(const s of S)caps.push(['Arm1'+s,'Arm3'+s,.24,'Arm2'+s],['Arm3'+s,'Hand'+s,.24,'Arm4'+s],...[1,2,3,4].flatMap(i=>[['Leg'+i+'_Coxa'+s,'Leg'+i+'_Tibia'+s,.17,'Body'],['Leg'+i+'_Tibia'+s,'Leg'+i+'_Ankle'+s,.14,'Body']]))
 const caster=new T.Raycaster();function ray(e){const b=canvas.getBoundingClientRect();caster.setFromCamera({x:2*(e.clientX-b.left)/b.width-1,y:1-2*(e.clientY-b.top)/b.height},camera);return caster.ray}
 function pick(r){
  let best=1e9,hit=null;const see=(p,k)=>{const z=p.distanceTo(r.origin);if(z<best){best=z;hit={k,p}}}
  const ends=[...caps.map(c=>[pos(c[0]),pos(c[1]),c[2],c[3]]),[o.Body.localToWorld(V(0,.05,.75)),pos('Body'),.55,'Body'],[pos('Sting'),o.Sting.localToWorld(V(...info.tip)),.12,'Sting'],...S.map(s=>[pos('Hand'+s),o['Hand'+s].localToWorld(V(info.grip[0]*(s==='_L'?1:-1),info.grip[1],info.grip[2])),.42,'Hand'+s])]
  for(const [a,b,rad,k] of ends){const p=V(),d=r.distanceSqToSegment(a,b,p);if(d<rad*rad)see(p.addScaledVector(r.direction,-Math.sqrt(rad*rad-d)),k)}
  return hit
 }
 const names={body:'Lưng giáp',belly:'Đốt bụng',tail:'Đuôi',arm:'Càng',claw:'Ngón càng',palp:'Hàm'};let mark=0,lastHit=''
 function weigh(){for(const b of list){b.c=pos(b.k);b.q=turn(b.k);b.m=b.mass;b.s=b.c.clone().multiplyScalar(b.mass);b.sq=b.c.lengthSq()*b.mass}for(let i=list.length-1;i>0;i--){const b=list[i],u=b.up;if(u){u.m+=b.m;u.s.add(b.s);u.sq+=b.sq}}for(const b of list)b.I=Math.max(b.sq-2*b.s.dot(b.c)+b.m*b.c.lengthSq(),0)+b.mass*.05}
 function force(k,p,F){      // F: a push in kg m/s
  weigh();let b=J.get(k);if(!b)return
  for(;b;b=b.up){
   const r=p.clone().sub(b.c);if(r.length()<.2)r.addScaledVector(V(0,.3,.2),1);const w=r.cross(F).divideScalar(b.I+(b.kind==='body'?500:0)),l=w.length(),m=b.w*b.limit*2.4;if(l>m)w.multiplyScalar(m/l)
   b.v.add(w.clone().applyQuaternion(b.q.clone().invert()));for(const c of b.kids)c.v.addScaledVector(w.clone().applyQuaternion(c.q.clone().invert()),c.kind==='body'?-.42:-.8)
  }
  slide.v.addScaledVector(F,1/slide.mass)
 }
 const ring=new T.Mesh(new T.RingGeometry(.84,1,48),new T.MeshBasicMaterial({color:0x9ffff0,transparent:true,depthTest:false,side:T.DoubleSide}));ring.renderOrder=15;ring.visible=false;scene.add(ring)
 const cord=new T.Line(new T.BufferGeometry().setFromPoints([V(),V()]),new T.LineBasicMaterial({color:0x82e5d5,transparent:true,depthTest:false}));cord.visible=false;cord.renderOrder=14;cord.frustumCulled=false;scene.add(cord)
 function show(k,p){mark=.45;ring.position.copy(p);lastHit=k;ui.target(names[J.get(k).kind]+' · '+k)}
 function strike(k,p,dir){const f=ui.force();show(k,p);force(k,p,dir.clone().normalize().multiplyScalar(1700*f));for(const s of S){J.get('Fang'+s).v.x-=2.2*Math.min(f,1.4);J.get('Palp1'+s).v.x-=3*Math.min(f,1.4)}}
 function kick(k){const p=pos(k),s=k.endsWith('_L')?-1:k.endsWith('_R')?1:Math.random()<.5?1:-1;strike(k,p.add(V(-.1*s,.25,.12)),V(s*.8,-.1,-.75))}
 let mode='strike',down=null,hold=null,aim=null,clock=0,left=0
 function setMode(m){mode=m;hold=null;aim=null;canvas.style.cursor=m==='pull'?'grab':m==='look'?'crosshair':''}
 canvas.addEventListener('pointerdown',e=>{if(e.button)return;down=[e.clientX,e.clientY];if(mode!=='pull')return;const h=pick(ray(e));if(!h)return;orbit.enabled=false;hold={k:h.k,on:o[h.k].worldToLocal(h.p.clone()),to:h.p.clone(),plane:new T.Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(V()),h.p)};show(h.k,h.p);canvas.style.cursor='grabbing'},true)
 canvas.addEventListener('pointermove',e=>{if(hold)ray(e).intersectPlane(hold.plane,hold.to);if(mode==='look'&&!e.buttons){const r=ray(e),h=pos('Body'),n=camera.position.clone().sub(h).normalize();aim=r.intersectPlane(new T.Plane().setFromNormalAndCoplanarPoint(n,h.addScaledVector(n,4)),V())||aim}})
 const free=()=>{if(hold){hold=null;orbit.enabled=true;canvas.style.cursor='grab'}down=null}
 canvas.addEventListener('pointerup',e=>{if(mode==='strike'&&down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<6){const r=ray(e),h=pick(r);if(h)strike(h.k,h.p,r.direction)}free()});canvas.addEventListener('pointercancel',free);canvas.addEventListener('pointerleave',()=>{aim=null})
 const stiff={tail:46,arm:16,belly:22}
 function step(dt){
  const damp=ui.damp()
  for(const b of list){
   const c=V();if(b.up&&b.kind!=='body'&&b.up.kind===b.kind)c.add(b.up.x).sub(b.x);for(const q of b.kids)if(q.kind===b.kind)c.add(q.x).sub(b.x);b.a=c.multiplyScalar(stiff[b.kind]||0).addScaledVector(b.want.clone().sub(b.x),b.w*b.w)
  }
  for(const b of list){b.v.addScaledVector(b.a,dt).multiplyScalar(1/(1+2*b.z*damp*b.w*dt));b.x.addScaledVector(b.v,dt);const l=b.x.length();if(l>b.limit){b.x.multiplyScalar(b.limit/l);const n=b.x.clone().normalize();b.v.addScaledVector(n,-Math.max(0,b.v.dot(n)))}}
  const s=slide;s.v.addScaledVector(s.x,-s.w*s.w*dt).multiplyScalar(1/(1+2*s.z*damp*s.w*dt));s.x.addScaledVector(s.v,dt);if(s.x.length()>s.limit){s.x.setLength(s.limit);s.v.multiplyScalar(.5)}if(s.x.y>.05){s.x.y=.05;s.v.y=Math.min(0,s.v.y)}
 }
 function look(){
  for(const b of list)b.want.setScalar(0);if(!aim||mode!=='look')return
  const d=aim.clone().sub(pos('Body')).normalize().applyQuaternion(turn('Body').invert()),y=clamp(Math.atan2(d.x,d.z),-1.2,1.2),p=clamp(-Math.asin(clamp(d.y,-1,1)),-.7,.7);J.get('Body').want.set(p*.12,y*.10,0);for(let i=1;i<6;i++)J.get('Tail'+i).want.set(-p*.05,y*.10,0);J.get('Telson').want.set(p*.2,y*.12,0);for(const s of S){J.get('Arm1'+s).want.set(p*.10,y*.10,0);J.get('Hand'+s).want.set(p*.12,y*.12,0)}
 }
 const quiet=()=>slide.x.lengthSq()+slide.v.lengthSq()<1e-9&&list.every(b=>b.x.lengthSq()+b.v.lengthSq()*.01+b.want.lengthSq()<1e-9)
 function spin(k,dq){const n=o[k],P=Q().setFromRotationMatrix(n.parent.matrixWorld);n.quaternion.premultiply(P.clone().invert().multiply(dq).multiply(P)).normalize();n.updateWorldMatrix(false,true)}
 let gap=0,moving=0,posed=false
 function apply(dt){      // after the move has posed the bones and before the picture
  for(const t of touched){t.p.copy(t.n.position);t.q.copy(t.n.quaternion)}posed=true;model.updateMatrixWorld(true);look();if(ring.visible=mark>0){mark-=dt;ring.quaternion.copy(camera.quaternion);ring.scale.setScalar(.12+(.45-mark)*1.3);ring.material.opacity=clamp(mark*2.2,0,1)}
  gap=0;moving=0;left+=Math.min(dt,.1);const n=Math.floor(left*120);left-=n/120;if(!hold&&quiet()){cord.visible=false;ui.moving(0);return}
  const feet=legs.map(l=>({l,p:pos(l.c[2]),q:turn(l.c[2])})),lay=()=>pose(feet)
  lay();cord.visible=!!hold
  if(hold){const a=o[hold.k].localToWorld(hold.on.clone()),f=hold.to.clone().sub(a).clampLength(0,1.4);cord.geometry.setFromPoints([a,hold.to]);if(n)force(hold.k,a,f.multiplyScalar(15000*ui.force()*n/120))}
  if(n){for(let i=0;i<n;i++)step(1/120);back();posed=true;model.updateMatrixWorld(true);lay()}
  ui.moving(moving)
 }
 function back(){if(!posed)return;posed=false;for(const t of touched){t.n.position.copy(t.p);t.n.quaternion.copy(t.q)}}
 function pose(feet){
  const inv=Q().setFromRotationMatrix(o.Body.parent.matrixWorld).invert();o.Body.position.add(slide.x.clone().applyQuaternion(inv));moving=0
  for(const b of list){const a=b.x.length();if(a>1e-6){moving+=a>.002;b.n.quaternion.multiply(Q().setFromAxisAngle(b.x.clone().divideScalar(a),a))}}
  model.updateMatrixWorld(true)
  if(ui.pin()){const grip=f=>1-ease((f.p.y-f.l.rest-.08)/.35)
   for(let i=0;i<4;i++){let most=.0003,mv=null;for(const f of feet){const g=grip(f);if(g<.99)continue;const [h,k,w]=f.l.c,a=pos(h),e=pos(k),c=pos(w),d=f.p.clone().sub(a),x=d.length()-(e.distanceTo(a)+e.distanceTo(c))*.9988;if(x>most){most=x;mv=d.setLength(x)}}if(!mv)break;o.Body.position.add(mv.applyQuaternion(inv));o.Body.updateWorldMatrix(false,true)}      // the body gives way before a planted foot does
   for(const f of feet){const g=grip(f);if(g<=0)continue;const [h,k,w]=f.l.c,a=pos(h),e=pos(k),c=pos(w),to=c.clone().lerp(f.p,g),r1=e.distanceTo(a),r2=e.distanceTo(c),u=to.clone().sub(a),d=clamp(u.length(),Math.abs(r1-r2)+.01,r1+r2-.0002);u.normalize();const side=e.clone().sub(a);side.addScaledVector(u,-side.dot(u)).normalize();const x=(d*d+r1*r1-r2*r2)/(2*d),y=Math.sqrt(Math.max(0,r1*r1-x*x)),ne=u.clone().multiplyScalar(x).addScaledVector(side,y);spin(h,Q().setFromUnitVectors(e.sub(a).normalize(),ne.normalize()));e.copy(pos(k));spin(k,Q().setFromUnitVectors(pos(w).sub(e).normalize(),to.clone().sub(e).normalize()));spin(w,turn(w).slerp(f.q,g).multiply(turn(w).invert()));if(g>.99)gap=Math.max(gap,pos(w).distanceTo(f.p))}
  }
 }
 function reset(){back();for(const b of [...list,slide]){b.x.setScalar(0);b.v.setScalar(0)}hold=null;aim=null;mark=0;ring.visible=cord.visible=false;left=0;orbit.enabled=true}
 return {apply,back,reset,kick,setMode,pick:e=>pick(ray(e)),stats:()=>({hit:lastHit,gap,moving,full:Math.max(...list.map(b=>b.x.length()/b.limit)),slide:slide.x.length(),ok:[...list,slide].every(b=>Number.isFinite(b.x.length()+b.v.length()))})}
}
