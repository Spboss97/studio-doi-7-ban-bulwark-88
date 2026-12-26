// Live forces on the dragon: strike, hold and pull, look. It lies on top of whatever move is playing.
// A blow F at p turns every joint above it by (p-joint)xF over the mass that hangs from that joint; the bones below are left behind, so it whips; planted feet stay where the move put them.
import * as T from 'three'
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion(),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),ease=x=>{x=clamp(x,0,1);return x*x*(3-2*x)},D=Math.PI/180
export function makeForces({nodes:o,model,scene,camera,canvas,orbit,web,ui}){
 const J=new Map(),list=[],pos=k=>V().setFromMatrixPosition(o[k].matrixWorld),turn=k=>Q().setFromRotationMatrix(o[k].matrixWorld),two=i=>String(i).padStart(2,'0')
 const add=(k,up,kind,hz,z,limit,mass)=>{if(!o[k])throw Error('Thiếu xương '+k);let b={k,up:J.get(up)||null,kind,w:hz*2*Math.PI,z,limit:limit*D,mass,kids:[],x:V(),v:V(),want:V(),n:o[k]};J.set(k,b);list.push(b);if(b.up)b.up.kids.push(b)}
 add('Pelvis',null,'body',1.7,.36,7,700)
 for(const [k,u] of [['Spine','Pelvis'],['Sternum','Spine'],['Chest','Sternum']])add(k,u,'body',2.1,.4,6,260)
 ;['Neck1','Neck2','Neck3','Nape'].forEach((k,i)=>add(k,i?['Neck1','Neck2','Neck3'][i-1]:'Chest','neck',1.9+.2*i,.34,17,70-9*i));add('Head','Nape','neck',2.5,.36,24,95);add('Jaw','Head','jaw',3.4,.3,30,14)
 for(let i=0;i<16;i++)add('Tail'+two(i),i?'Tail'+two(i-1):'Pelvis','tail',1.9-.04*i,.27,9+.55*i,30*(1-i/17))
 for(const s of ['_L','_R']){
  add('WingBase'+s,'Sternum','wing',1.8,.36,20,45);add('WingElbow'+s,'WingBase'+s,'wing',2.1,.34,20,34);add('WingWrist'+s,'WingElbow'+s,'wing',2.3,.34,22,14)
  for(let j=0;j<4;j++)['Finger','Phalanx','Hook','Tip'].forEach((k,i,a)=>add(k+j+s,i?a[i-1]+j+s:'WingWrist'+s,'finger',2.5+.25*i,.28,15,5-i))
 }
 const slide={x:V(),v:V(),w:2*Math.PI*1.7,z:.36,limit:.42,mass:420}
 const skin=web.map(([k,ks,ws])=>({k,n:o[k],ks,ws,x:V(),v:V(),limit:/2_.$/.test(k)?.42:.3})),skinOf=new Map(skin.map(b=>[b.k,b]))
 const legs=[['Shoulder','Elbow','Wrist'],['Hip','Knee','Hock']].flatMap(c=>['_L','_R'].map(s=>{c=c.map(k=>k.slice(0).replace(/_.$/,'')+s);return {c,rest:0}}))
 model.updateMatrixWorld(true);for(const l of legs)l.rest=pos(l.c[2]).y
 const touched=[...new Set([...list.map(b=>b.k),...skin.map(b=>b.k),...legs.flatMap(l=>l.c)])].map(k=>({n:o[k],p:V(),q:Q()}))
 // where a pointer can meet the dragon: rounded bones, and the skin of the wings as a loose net
 const caps=[['Head','Nose',.36,'Head'],['Jaw','Chin',.28,'Jaw'],['Nape','Head',.46,'Nape'],['Neck3','Nape',.52,'Neck3'],['Neck2','Neck3',.50,'Neck2'],['Neck1','Neck2',.58,'Neck1'],['Chest','Neck1',.85,'Chest'],['Spine','Chest',.88,'Sternum'],['Haunch','Spine',.76,'Spine'],['Haunch','Tail00',.6,'Pelvis']],net=[]
 for(let i=1;i<16;i++)caps.push(['Tail'+two(i-1),'Tail'+two(i),.52-.026*i,'Tail'+two(i)])
 for(const s of ['_L','_R']){
  for(const [a,b,r,h] of [['Shoulder','Elbow',.40,'Chest'],['Elbow','Wrist',.32,'Chest'],['Wrist','Palm',.30,'Chest'],['Hip','Knee',.50,'Pelvis'],['Knee','Hock',.34,'Pelvis'],['Hock','Heel',.30,'Pelvis'],['WingBase','WingElbow',.32,'WingBase'],['WingElbow','WingWrist',.22,'WingElbow']])caps.push([a+s,b+s,r,h+s in o&&J.has(h+s)?h+s:h])
  const edge=(j,r)=>j<4?['Phalanx','Hook','Tip'][r]+j+s:['WingElbow'+s,'WingBase'+s,'Haunch'][r]
  for(let j=0;j<4;j++){
   ['Finger','Phalanx','Hook'].forEach((k,i,a)=>caps.push([k+j+s,(a[i+1]||'Tip')+j+s,.15,k+j+s]))
   const row=r=>[edge(j,r),'Mang'+j+'0'+r+s,'Mang'+j+'1'+r+s,edge(j+1,r)]
   for(let c=0;c<3;c++){const h=r=>row(r)[c?c>1?2:1:1];net.push(['WingWrist'+s,row(0)[c],row(0)[c+1],h(0)]);for(let r=0;r<2;r++){net.push([row(r)[c],row(r)[c+1],row(r+1)[c+1],h(r)],[row(r)[c],row(r+1)[c+1],row(r+1)[c],h(r+1)])}}
  }
 }
 const caster=new T.Raycaster();function ray(e){const b=canvas.getBoundingClientRect();caster.setFromCamera({x:2*(e.clientX-b.left)/b.width-1,y:1-2*(e.clientY-b.top)/b.height},camera);return caster.ray}
 function pick(r){
  let best=1e9,hit=null;const at={},g=k=>at[k]||(at[k]=pos(k)),see=(p,k)=>{const z=p.distanceTo(r.origin);if(z<best){best=z;hit={k,p}}}
  for(const [a,b,rad,k] of caps){const p=V(),d=r.distanceSqToSegment(g(a),g(b),p);if(d<rad*rad)see(p.addScaledVector(r.direction,-Math.sqrt(rad*rad-d)),k)}
  for(const [a,b,c,k] of net){const p=r.intersectTriangle(g(a),g(b),g(c),false,V());if(p)see(p,k)}
  return hit
 }
 const names={body:'Thân',neck:'Đầu và cổ',jaw:'Hàm',tail:'Đuôi',wing:'Khung cánh',finger:'Ngón cánh'};let mark=0,lastHit=''
 // the turning mass that hangs from a joint, in the pose it is in now
 function weigh(){for(const b of list){b.c=pos(b.k);b.q=turn(b.k);b.m=b.mass;b.s=b.c.clone().multiplyScalar(b.mass);b.sq=b.c.lengthSq()*b.mass}for(let i=list.length-1;i>0;i--){const b=list[i],u=b.up;if(u){u.m+=b.m;u.s.add(b.s);u.sq+=b.sq}}for(const b of list)b.I=Math.max(b.sq-2*b.s.dot(b.c)+b.m*b.c.lengthSq(),0)+b.mass*.12}
 function force(k,p,F,fresh=true){      // F: a push in kg m/s
  let sk=skinOf.get(k),b;if(fresh)weigh()
  if(sk){for(const s of skin)if(s.k.endsWith(k.slice(-2))){const d=pos(s.k).distanceTo(p);s.v.addScaledVector(F,.032*Math.exp(-d*d/1.2))}b=J.get(sk.ks.filter(q=>J.has(q)).sort((a,c)=>pos(a).distanceTo(p)-pos(c).distanceTo(p))[0]||'WingWrist'+k.slice(-2))}else b=J.get(k)
  if(!b)return;const first=b
  for(;b;b=b.up){
   const r=p.clone().sub(b.c);if(r.length()<.2)r.addScaledVector(V(0,.3,.3),1);const w=r.cross(F).divideScalar(b.I+(b.kind==='body'?300:0)),l=w.length(),m=b.w*b.limit*2.6;if(l>m)w.multiplyScalar(m/l)
   b.v.add(w.clone().applyQuaternion(b.q.clone().invert()));for(const c of b.kids)if(c.kind!=='jaw')c.v.addScaledVector(w.clone().applyQuaternion(c.q.clone().invert()),-.42)
  }
  slide.v.addScaledVector(F,1/slide.mass);return first
 }
 const ring=new T.Mesh(new T.RingGeometry(.84,1,48),new T.MeshBasicMaterial({color:0xffda85,transparent:true,depthTest:false,side:T.DoubleSide}));ring.renderOrder=15;ring.visible=false;scene.add(ring)
 const cord=new T.Line(new T.BufferGeometry().setFromPoints([V(),V()]),new T.LineBasicMaterial({color:0xffcc74,transparent:true,depthTest:false}));cord.visible=false;cord.renderOrder=14;cord.frustumCulled=false;scene.add(cord)
 function show(k,p){mark=.45;ring.position.copy(p);const b=J.get(k);lastHit=k;ui.target((b?names[b.kind]:'Màng cánh')+' · '+k)}
 function strike(k,p,dir){const f=ui.force();show(k,p);force(k,p,dir.clone().normalize().multiplyScalar(560*f));J.get('Jaw').v.x+=(/Head|Nape|Neck|Jaw/.test(k)?5.5:3)*Math.min(f,1.4)}
 function kick(k){const p=pos(k),s=k.endsWith('_L')?-1:k.endsWith('_R')?1:Math.random()<.5?1:-1;strike(k,p.add(V(-.1*s,.22,.1)),/Mang|Finger|Wing/.test(k)?V(.35*s,-.8,-.5):V(s,-.15,-.3))}
 let mode='strike',down=null,hold=null,aim=null,clock=0,left=0,out=[]
 function setMode(m){mode=m;hold=null;aim=null;canvas.style.cursor=m==='pull'?'grab':m==='look'?'crosshair':''}
 canvas.addEventListener('pointerdown',e=>{if(e.button)return;down=[e.clientX,e.clientY];if(mode!=='pull')return;const h=pick(ray(e));if(!h)return;orbit.enabled=false;hold={k:h.k,on:o[h.k].worldToLocal(h.p.clone()),to:h.p.clone(),plane:new T.Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(V()),h.p)};show(h.k,h.p);canvas.style.cursor='grabbing'},true)
 canvas.addEventListener('pointermove',e=>{if(hold)ray(e).intersectPlane(hold.plane,hold.to);if(mode==='look'&&!e.buttons){const r=ray(e),h=pos('Head'),n=camera.position.clone().sub(h).normalize();aim=r.intersectPlane(new T.Plane().setFromNormalAndCoplanarPoint(n,h.addScaledVector(n,4)),V())||aim}})
 const free=()=>{if(hold){hold=null;orbit.enabled=true;canvas.style.cursor='grab'}down=null}
 canvas.addEventListener('pointerup',e=>{if(mode==='strike'&&down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<6){const r=ray(e),h=pick(r);if(h)strike(h.k,h.p,r.direction)}free()});canvas.addEventListener('pointercancel',free);canvas.addEventListener('pointerleave',()=>{aim=null})
 function step(dt){
  clock+=dt;const soft=ui.damp(),wind=ui.wind(),gust=wind*(1+.5*Math.sin(2.1*clock)+.35*Math.sin(5.3*clock+1))
  for(const b of list){      // a joint pulls its neighbours a little its way: the blow travels
   const c=V();if(b.up&&b.kind!=='body'&&b.up.kind===b.kind)c.add(b.up.x).sub(b.x);for(const q of b.kids)if(q.kind===b.kind)c.add(q.x).sub(b.x);b.a=c.multiplyScalar(b.kind==='tail'?70:b.kind==='neck'?34:22).addScaledVector(b.want.clone().sub(b.x),b.w*b.w)
   if(wind&&(b.kind==='finger'||b.kind==='wing')){const s=b.k.endsWith('_L')?1:-1,f=gust*Math.sin(3.1*clock+(b.k.charCodeAt(b.k.length-3)%7)*.6);b.a.z+=s*f*(b.kind==='wing'?1.6:7);b.a.y+=s*gust*(b.kind==='wing'?1.2:1.5)}
   if(wind&&b.kind==='tail')b.a.y+=gust*1.4*Math.sin(2.3*clock-b.k.slice(4)*.35)
  }
  for(const b of list){b.v.addScaledVector(b.a,dt).multiplyScalar(1/(1+2*b.z*soft*b.w*dt));b.x.addScaledVector(b.v,dt);const l=b.x.length();if(l>b.limit){b.x.multiplyScalar(b.limit/l);const n=b.x.clone().normalize();b.v.addScaledVector(n,-Math.max(0,b.v.dot(n)))}}
  const s=slide;s.v.addScaledVector(s.x,-s.w*s.w*dt).multiplyScalar(1/(1+2*s.z*soft*s.w*dt));s.x.addScaledVector(s.v,dt);if(s.x.length()>s.limit){s.x.setLength(s.limit);s.v.multiplyScalar(.5)}if(s.x.y>.12){s.x.y=.12;s.v.y=Math.min(0,s.v.y)}
  skin.forEach((b,i)=>{b.v.addScaledVector(b.x,-420*dt);if(wind){const f=gust*(1+.6*Math.sin(6.5*clock-i*.7));b.v.x+=(b.k.endsWith('_L')?1:-1)*f*8*dt;b.v.y+=f*13*dt*Math.sin(4*clock+i);b.v.z-=f*34*dt}b.v.multiplyScalar(1/(1+9*soft*dt));b.x.addScaledVector(b.v,dt);const l=b.x.length();if(l>b.limit){b.x.multiplyScalar(b.limit/l);b.v.multiplyScalar(.6)}})
 }
 function look(){
  for(const b of list)b.want.setScalar(0);if(!aim||mode!=='look')return
  const d=aim.clone().sub(pos('Head')).normalize().applyQuaternion(turn('Head').invert()),y=clamp(Math.atan2(d.x,d.z),-1.5,1.5),p=clamp(-Math.asin(clamp(d.y,-1,1)),-.9,.9);for(const [k,w] of [['Neck1',.14],['Neck2',.16],['Neck3',.18],['Nape',.18],['Head',.30]])J.get(k).want.set(p*w,y*w,0)
 }
 const quiet=()=>slide.x.lengthSq()+slide.v.lengthSq()<1e-9&&list.every(b=>b.x.lengthSq()+b.v.lengthSq()*.01+b.want.lengthSq()<1e-9)&&skin.every(b=>b.x.lengthSq()+b.v.lengthSq()*.01<1e-9)
 function spin(k,dq){const n=o[k],P=Q().setFromRotationMatrix(n.parent.matrixWorld);n.quaternion.premultiply(P.clone().invert().multiply(dq).multiply(P)).normalize();n.updateWorldMatrix(false,true)}
 let gap=0,moving=0,posed=false
 function apply(dt){      // after the move has posed the bones and before the picture
  for(const t of touched){t.p.copy(t.n.position);t.q.copy(t.n.quaternion)}posed=true;model.updateMatrixWorld(true);look();if(ring.visible=mark>0){mark-=dt;ring.quaternion.copy(camera.quaternion);ring.scale.setScalar(.1+(.45-mark)*1.1);ring.material.opacity=clamp(mark*2.2,0,1)}
  gap=0;moving=0;left+=Math.min(dt,.1);const n=Math.floor(left*120);left-=n/120;if(!hold&&!ui.wind()&&quiet()){cord.visible=false;ui.moving(0);return}
  const feet=legs.map(l=>({l,p:pos(l.c[2]),q:turn(l.c[2])})),was=skin.map(b=>({p:pos(b.k),q:turn(b.k),of:b.ks.map(k=>o[k].matrixWorld.clone())}))
  was.low=ends.map(e=>endOf(e).y);pose(feet,was);cord.visible=!!hold
  if(hold){const a=o[hold.k].localToWorld(hold.on.clone()),f=hold.to.clone().sub(a).clampLength(0,1.6);cord.geometry.setFromPoints([a,hold.to]);if(n){force(hold.k,a,f.multiplyScalar(5200*ui.force()*n/120))}}
  for(const b of list)if((b.kind==='tail'||/^(Tip|Hook|WingWrist)/.test(b.k))&&n){const y=pos(b.k).y,r=b.kind==='tail'?.42-.021*+b.k.slice(4):.12;if(y<r){let u=b.up;for(let i=0;i<3&&u;i++,u=u.up){const w=pos(b.k).sub(pos(u.k)).cross(V(0,1,0)).normalize().multiplyScalar((r-y)*14);u.v.add(w.applyQuaternion(turn(u.k).invert()))}}}      // the ground pushes back
  if(n){for(let i=0;i<n;i++)step(1/120);back();posed=true;model.updateMatrixWorld(true);pose(feet,was)}
  ui.moving(moving)
 }
 function back(){if(!posed)return;posed=false;for(const t of touched){t.n.position.copy(t.p);t.n.quaternion.copy(t.q)}}
 // no wing, tail or neck goes through the floor: a bone whose end would is turned up until it lies on it
 const ends=list.filter(b=>['tail','wing','finger','neck'].includes(b.kind)&&b.k!=='Head').map(b=>{const c=b.kids.find(c=>c.kind!=='jaw'&&c.kind!=='body');return {k:b.k,kid:b.k.startsWith('WingWrist')?null:c&&c.k,tip:c?null:b.n.position.clone().multiplyScalar(b.kind==='tail'?.9:1.1),r:b.kind==='tail'?.42-.023*+b.k.slice(4):b.kind==='neck'?.5:.12}}).filter(e=>e.kid||e.tip)
 const endOf=e=>e.kid?pos(e.kid):o[e.k].localToWorld(e.tip.clone())
 function floor(low){ends.forEach((e,i)=>{const r=Math.min(e.r,low[i]),q=endOf(e);if(q.y>=r)return;const a=pos(e.k),d=q.sub(a),l=d.length();d.divideScalar(l);const w=Math.asin(clamp((r-a.y)/l,-1,.95))-Math.asin(clamp(d.y,-1,1));if(w>0)spin(e.k,Q().setFromAxisAngle(d.cross(V(0,1,0)).normalize(),w))})}
 function pose(feet,was){
  const inv=Q().setFromRotationMatrix(o.Pelvis.parent.matrixWorld).invert();o.Pelvis.position.add(slide.x.clone().applyQuaternion(inv));moving=0
  for(const b of list){const a=b.x.length();if(a>1e-6){moving+=a>.002;b.n.quaternion.multiply(Q().setFromAxisAngle(b.x.clone().divideScalar(a),a))}}
  model.updateMatrixWorld(true);floor(was.low)
  if(ui.pin()){const grip=f=>1-ease((f.p.y-f.l.rest-.12)/.5)
   for(let i=0;i<4;i++){let most=.0005,mv=null;for(const f of feet){const g=grip(f);if(g<.99)continue;const [h,k,w]=f.l.c,a=pos(h),e=pos(k),c=pos(w),d=f.p.clone().sub(a),x=d.length()-(e.distanceTo(a)+e.distanceTo(c))*.9985;if(x>most){most=x;mv=d.setLength(x)}}if(!mv)break;o.Pelvis.position.add(mv.applyQuaternion(inv));o.Pelvis.updateWorldMatrix(false,true)}      // the body gives way before a planted foot does
   for(const f of feet){const g=grip(f);if(g<=0)continue;const [h,k,w]=f.l.c,a=pos(h),e=pos(k),c=pos(w),to=c.clone().lerp(f.p,g),r1=e.distanceTo(a),r2=e.distanceTo(c),u=to.clone().sub(a),d=clamp(u.length(),Math.abs(r1-r2)+.01,r1+r2-.0005);u.normalize();const side=e.clone().sub(a);side.addScaledVector(u,-side.dot(u)).normalize();const x=(d*d+r1*r1-r2*r2)/(2*d),y=Math.sqrt(Math.max(0,r1*r1-x*x)),ne=u.clone().multiplyScalar(x).addScaledVector(side,y);spin(h,Q().setFromUnitVectors(e.sub(a).normalize(),ne.normalize()));e.copy(pos(k));spin(k,Q().setFromUnitVectors(pos(w).sub(e).normalize(),to.clone().sub(e).normalize()));spin(w,turn(w).slerp(f.q,g).multiply(turn(w).invert()));if(g>.99)gap=Math.max(gap,pos(w).distanceTo(f.p))}
  }
  skin.forEach((b,i)=>{      // the skin hangs between its fingers wherever they have gone, plus its own flutter
   const p=V(),q=new T.Vector4(),s=was[i];let q0;b.ks.forEach((k,j)=>{const m=o[k].matrixWorld.clone().multiply(s.of[j].clone().invert()),r=Q().setFromRotationMatrix(m);p.addScaledVector(s.p.clone().applyMatrix4(m),b.ws[j]);q0=q0||r;const t=b.ws[j]*(q0.dot(r)<0?-1:1);q.x+=r.x*t;q.y+=r.y*t;q.z+=r.z*t;q.w+=r.w*t});p.add(b.x);p.y=Math.max(p.y,Math.min(s.p.y,.06))
   const P=b.n.parent.matrixWorld;b.n.position.copy(p.applyMatrix4(P.clone().invert()));b.n.quaternion.copy(Q().setFromRotationMatrix(P).invert().multiply(new T.Quaternion(q.x,q.y,q.z,q.w).normalize().multiply(s.q)));b.n.updateWorldMatrix(false,true)
  })
 }
 function reset(){back();for(const b of [...list,...skin,slide]){b.x.setScalar(0);b.v.setScalar(0)}hold=null;aim=null;mark=0;ring.visible=cord.visible=false;left=0;orbit.enabled=true}
 return {apply,back,reset,kick,setMode,pick:e=>pick(ray(e)),stats:()=>({hit:lastHit,gap,moving,full:Math.max(...list.map(b=>b.x.length()/b.limit)),skin:Math.max(...skin.map(b=>b.x.length())),slide:slide.x.length(),ok:[...list,...skin,slide].every(b=>Number.isFinite(b.x.length()+b.v.length()))})}
}
