import * as T from 'three'
import {makeForces} from './luc.src.js'
import {makeFire} from './lua.src.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'
const $=id=>document.getElementById(id),stage=$('stage'),status=$('status'),qa=location.search.includes('qa')
const vec=(...x)=>new T.Vector3(...x)
const catalog=SKILLS, HG=window.HG,joints=HG.joints
async function load(){
 let file=new Uint8Array(HG.bytes),offset=0
 window.readDrake=s=>{
  let bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),a=>a.charCodeAt(0))
  file.set(bytes,offset);offset+=bytes.length
 }
 for(let j=0;offset<file.length;j++){
  await new Promise((ok,fail)=>{
   let e=document.createElement('script')
   e.src='./Preview/part'+j+'.js';e.onload=()=>{e.remove();ok()};e.onerror=()=>fail(new Error('Thiếu '+e.src))
   document.head.append(e)
  })
  status.textContent='Đang nạp mô hình  ·  '+Math.round(100*offset/file.length)+'%'
 }
 delete window.readDrake
 status.textContent='Đang giải mã vật liệu và chuyển động…'
 const gltf=await new GLTFLoader().parseAsync(file.buffer,'')
 file=null
 return gltf
}
async function main(){
 let renderer=new T.WebGLRenderer({antialias:!qa,alpha:true,preserveDrawingBuffer:qa})
 stage.prepend(renderer.domElement)
 renderer.setPixelRatio(qa?1:Math.min(devicePixelRatio,1.65))
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.13
 let scene=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.02,140)
 const ctl=new OrbitControls(cam,renderer.domElement)
 ctl.minDistance=.31;ctl.maxDistance=65;ctl.enableDamping=true;ctl.dampingFactor=.13
 function resize(){
  let w=stage.clientWidth,h=stage.clientHeight;cam.aspect=w/h;cam.updateProjectionMatrix();renderer.setSize(w,h)
 }
 resize();addEventListener('resize',resize)
 const pmrem=new T.PMREMGenerator(renderer),env=new RoomEnvironment()
 scene.environment=pmrem.fromScene(env,.043).texture;scene.environmentIntensity=.62
 env.dispose();pmrem.dispose()
 function light(x,y,z,c,i){let s=new T.DirectionalLight(c,i);s.position.set(x,y,z);scene.add(s)}
 light(-6,9,7,0xffe0bf,2.45);light(7,5,2,0xc1d7ff,1.45);light(0,7,-6,0xffc69c,2.9)
 let g=await load(),model=g.scene;scene.add(model)
 let nodes={},skins=[]
 model.traverse(o=>{
  if(o.isBone)nodes[o.name]=o
  if(o.isSkinnedMesh){o.frustumCulled=false;skins.push(o);if(o.material.map)o.material.map.anisotropy=4}
 })
 let sk=new T.SkeletonHelper(model)
 sk.material.depthTest=false;sk.material.transparent=true;sk.renderOrder=9;sk.visible=false;scene.add(sk)
 let marker=new T.Mesh(new T.SphereGeometry(1,14,10),new T.MeshBasicMaterial({color:0xffbb3d,depthTest:false,transparent:true}))
 marker.renderOrder=12;scene.add(marker)
 const floor=new T.Mesh(new T.PlaneGeometry(10.5,7),new T.ShaderMaterial({
   transparent:true,depthWrite:false,side:T.DoubleSide,
   vertexShader:'varying vec2 st;void main(){st=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 st;void main(){gl_FragColor=vec4(.012,.007,.011,.74*pow(max(0.,1.-dot(st,st)),3.));}'
 }))
 floor.rotation.x=-Math.PI/2;floor.position.set(0,-.023,-.61);scene.add(floor)
 // ground lines that run under the dragon at the speed its feet are made for, so a slipping foot would show
 const speeds={Walk:1.288,Run:6.081},lines=new T.Mesh(new T.PlaneGeometry(44,44),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{go:{value:0}},
   vertexShader:'varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
   fragmentShader:'varying vec3 w;uniform float go;float l(float x){float d=abs(fract(x)-.5);return 1.-smoothstep(0.,fwidth(x)*1.4,.5-d);}void main(){float a=max(l(w.x),l(w.z+go));gl_FragColor=vec4(.93,.83,.70,.20*a*smoothstep(20.,4.,length(w.xz)));}'}))
 lines.rotation.x=-Math.PI/2;lines.position.y=-.012;scene.add(lines)
 let m=new T.AnimationMixer(model),cur,ix=0,elapsed=0,run=!qa,frames=150,dirty,tracking=null
 const info=['Thở tại chỗ','Đi bộ','Chạy','Cất cánh','Bay','Hạ cánh','Trúng đòn','Gục xuống']
 const hurt=['Thách đấu: dậm chân, gầm, chồm lên','Trúng đòn bên trái','Trúng đòn bên phải','Trúng đuôi','Trúng cánh trái']
 for(let [a,b,label] of [[0,8,'Cơ bản'],[28,33,'Phản ứng'],[8,28,'Kỹ năng']]){
  let group=document.createElement('optgroup');group.label=label
  for(let j=a;j<b;j++)group.append(new Option(j<8?info[j]:j>27?hurt[j-28]:('0'+(j-7)).slice(-2)+' · '+catalog[j-8][1],j))
  $('clip').append(group)
 }
 for(let [name] of joints)$('joint').append(new Option(name,name))
 const pct=id=>+$(id).value/100,forces=makeForces({nodes,model,scene,camera:cam,canvas:renderer.domElement,orbit:ctl,web:HG.web,ui:{force:()=>pct('force'),wind:()=>pct('wind'),damp:()=>pct('damp'),pin:()=>$('pin').checked,target:s=>$('target').textContent=s,moving:n=>$('moving').textContent=n?n+' khớp đang phản ứng':'Đang đứng yên theo hoạt ảnh'}})
 const tips={strike:'Nhấn vào bất kỳ chỗ nào trên rồng.',pull:'Giữ một chỗ trên rồng, kéo rồi thả.',look:'Di chuột, rồng nhìn theo.'}
 for(const e of document.querySelectorAll('[data-tool]'))e.onclick=()=>{forces.setMode(e.dataset.tool);$('tip').textContent=tips[e.dataset.tool];for(const q of document.querySelectorAll('[data-tool]'))q.classList.toggle('on',q===e)}
 for(const e of document.querySelectorAll('[data-kick]'))e.onclick=()=>forces.kick(e.dataset.kick)
 const knobs=()=>{for(const id of ['force','wind','damp'])$(id).nextElementSibling.value=$(id).value+'%'};for(const id of ['force','wind','damp'])$(id).oninput=knobs
 $('calm').onclick=()=>{forces.reset();$('force').value=$('damp').value=100;$('wind').value=0;$('pin').checked=true;knobs()}
 let bone=nodes.Jaw,prevRot=null
 function undo(){if(prevRot)bone.quaternion.copy(prevRot);prevRot=null}
 function setBone(name){
  undo();bone=nodes[name];$('joint').value=name;$('bend').value=0;$('deg').textContent='0°'
  let d=joints.find(q=>q[0]===name)
  $('detail').textContent=d[1]?'Xương cha '+d[1]+' · '+Number(d[2]).toLocaleString('vi-VN')+' đỉnh chịu ảnh hưởng.':'Điều khiển toàn bộ mô hình.'
  if(tracking)focus()
 }
 setBone('Jaw')
 function play(v){run=v;$('play').textContent=v?'Tạm dừng':'Phát'}
 const flames=makeFire(scene,nodes,catalog);let reach=[]
 function choose(j){
  forces.reset();undo();ix=j;elapsed=0;tracking=null
  if(cur)cur.stop()
  cur=m.clipAction(g.animations[j]).reset()
  cur.clampWhenFinished=true;cur.setLoop(T.LoopOnce,1);cur.play();frames=Math.round(cur.getClip().duration*30)
  $('clip').value=j;$('time').max=frames
  const row=catalog[j-8]
  $('actionNote').textContent=row?(row.slice(5).join(',').replaceAll('"','')+'  ·  '+row[3]+'–'+row[4]):cur.getClip().name+'  ·  '+frames+' khung ở 30 hình/giây.'
  reach=flames.bake(j>7&&j<28?j-7:0,frames,t=>{cur.paused=false;cur.time=Math.min(cur.getClip().duration-1e-6,t);m.update(0);model.updateMatrixWorld()});cur.time=0
  m.update(0);model.updateMatrixWorld()
 }
 choose(0);play(run)
 function place(t,d,dist){ctl.target.copy(t);cam.position.copy(t).addScaledVector(vec(...d).normalize(),dist);ctl.update()}
 const hulls=HG.hulls
 function fit(d){
  tracking=null
  let cloud=hulls[g.animations[ix].name],dir=vec(...d).normalize(),right=vec().crossVectors(cam.up,dir).normalize(),up=vec().crossVectors(dir,right)
  let t=Math.tan(cam.fov*Math.PI/360)*.90,s=t*cam.aspect
  let a=-Infinity,b=a,c=a,h=a
  for(let i=0;i<cloud.length;i+=3){
    let p=vec().fromArray(cloud,i).multiplyScalar(.001),z=p.dot(dir),x=p.dot(right),y=p.dot(up)
    a=Math.max(a,z+x/s);b=Math.max(b,z-x/s);c=Math.max(c,z+y/t);h=Math.max(h,z-y/t)
  }
  for(const q of reach){const z=q.dot(dir),x=q.dot(right),y=q.dot(up);a=Math.max(a,z+x/s);b=Math.max(b,z-x/s);c=Math.max(c,z+y/t);h=Math.max(h,z-y/t)}      // keep the fire in the picture
  place(right.multiplyScalar((a-b)*s/2).addScaledVector(up,(c-h)*t/2),d,Math.max(a+b,c+h)*.5)
 }
 function all(){fit([.52,.105,.85])}
 addEventListener('resize',()=>{if(!tracking)all()})
 function focus(){
  tracking=bone;let p=bone.getWorldPosition(vec()),small=/Lid|Eye|Nostril|Lip|Brow|Nose|Tongue/.test(bone.name)
  let d=small?1.32:/Toe|Claw|Talon|Digit|FingerJoint/.test(bone.name)?2.8:/Head|Jaw|Muzzle|Throat|Cheek/.test(bone.name)?4.4:8.6
  place(p,[bone.name.endsWith('_R')?-.79:.79,.14,.69],d)
 }
 for(let [title,fn] of [['Toàn thân',all],['Mặt bên',()=>place(vec(0,4.38,-1.03),[1,.023,.07],Math.max(22.8,26/cam.aspect))],['Đầu & hàm',()=>{setBone('Jaw');focus()}],['Cơ đùi',()=>{setBone('Quadriceps_L');focus()}],['Ngón chân',()=>{setBone('Digit2_L');focus()}],['Khớp cánh',()=>{setBone('WingWrist_L');focus()}],['Đuôi',()=>{setBone('Tail08');focus()}],['Cánh gập',()=>{choose(0);place(vec(0,2.9,-1.3),[.8,.35,-.75],Math.max(17,20/cam.aspect))}],['Lưng khi bay',()=>{choose(4);play(false);place(vec(0,2.8,-.76),[0,1,.001],Math.max(27,34/cam.aspect))}]]){
  let e=document.createElement('button');e.textContent=title;e.onclick=()=>{tracking=null;if(title==='Mặt bên')fit([1,.022,.058]);else if(title==='Lưng khi bay'){choose(4);play(false);fit([0,1,.001])}else fn()};$('views').append(e)
 }
 all()
 $('clip').onchange=e=>{choose(+e.target.value);play(true);all()}
 $('play').onclick=()=>play(!run)
 $('time').oninput=e=>{play(false);elapsed=+e.target.value/30}
 $('joint').onchange=e=>{setBone(e.target.value);sk.visible=true;$('bones').classList.add('on')}
 $('bend').oninput=e=>{play(false);$('deg').textContent=e.target.value+'°'}
 $('clear').onclick=()=>setBone(bone.name)
 $('focus').onclick=focus
 $('wire').onclick=()=>{let on=$('wire').classList.toggle('on');skins.forEach(o=>o.material.wireframe=on)}
 $('bones').onclick=()=>sk.visible=$('bones').classList.toggle('on')
 $('vfx').onclick=()=>$('vfx').classList.toggle('on')
 const fx=makeFX(scene,nodes)
 let last=performance.now()
 function draw(now){
  let delta=Math.min(.12,(now-last)/1000);last=now;forces.back();undo()
  let duration=cur.getClip().duration
  if(run)elapsed=(elapsed+delta*Number($('speed').value))%duration
  $('clock').textContent=Math.round(elapsed*30)+' / '+frames
  $('time').value=Math.round(elapsed*30)
  cur.paused=false;cur.time=Math.min(duration-1e-6,elapsed);m.update(0)
  prevRot=bone.quaternion.clone()
  bone.rotateOnAxis({x:vec(1,0,0),y:vec(0,1,0),z:vec(0,0,1)}[$('axis').value],Number($('bend').value)*Math.PI/180)
  forces.apply(delta)
  bone.getWorldPosition(marker.position);marker.visible=sk.visible||+$('bend').value!==0
  marker.scale.setScalar(cam.position.distanceTo(marker.position)*.0034)
  if(tracking){cam.position.add(marker.position.clone().sub(ctl.target));ctl.target.copy(marker.position)}
  floor.visible=cam.position.y>.35;lines.visible=cam.position.y>0;if(run)lines.material.uniforms.go.value+=delta*Number($('speed').value)*(speeds[cur.getClip().name]||0)
  fx(ix,elapsed,$('vfx').classList.contains('on'));flames.draw(elapsed,$('vfx').classList.contains('on'))
  ctl.update();renderer.render(scene,cam)
  if(!qa)requestAnimationFrame(draw)
 }
 draw(performance.now());status.remove()
 if(qa)window.thu={forces,nodes,cam,draw:ms=>draw(last+ms),ground:()=>{let y=9;for(const k in nodes)y=Math.min(y,nodes[k].getWorldPosition(vec()).y);return y},go(j,time){if(j!==ix)choose(j);elapsed=time},still(ms){last+=ms;forces.back();undo();cur.time=Math.min(cur.getClip().duration-1e-6,elapsed);m.update(0);prevRot=bone.quaternion.clone();forces.apply(ms/1000)}}
 if(qa)window.testDrake=(j,f,name)=>{
  if(j!==ix){choose(j);all()}
  elapsed=f*cur.getClip().duration
  if(name){setBone(name);focus();sk.visible=true;$('bend').value='12'}
  draw(performance.now())
  return [cur.getClip().name,Object.keys(nodes).length,skins.length,renderer.info.render.triangles,...nodes.Nose.getWorldPosition(vec()).toArray()]
 }
}
main().catch(e=>{status.textContent='Không nạp được mô hình. '+e.message;console.error(e)})

// A lightweight real-time effects pass. Particle origins follow animated joints in world space.
function makeFX(scene,nodes){
 const count=1050,points=new T.BufferGeometry(),pos=new Float32Array(count*3),col=pos.slice(),size=new Float32Array(count)
 for(const [n,d,s] of [['position',pos,3],['tint',col,3],['radius',size,1]])points.setAttribute(n,new T.BufferAttribute(d,s))
 const mat=new T.ShaderMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false,
  vertexShader:'attribute vec3 tint;attribute float radius;varying vec3 c;void main(){c=tint;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(radius*1550./-p.z,1.,185.);}',
  fragmentShader:'varying vec3 c;void main(){vec2 q=gl_PointCoord*2.-1.;float f=max(0.,1.-dot(q,q));gl_FragColor=vec4(c,f*f*f);}'})
 const cloud=new T.Points(points,mat);cloud.frustumCulled=false;scene.add(cloud)
 let fire=new T.PointLight(0xff6816,0,4);scene.add(fire)
 let rnd=i=>(Math.sin(i*379.2+14)*8547.5%1+1)%1
 let get=(k,x=0,y=0,z=0)=>nodes[k].localToWorld(vec(x,y,z))
 return (index,time,on)=>{
  let j=index-7,m=catalog[j-1],p=m?(time*30-m[3])/(m[4]-m[3]):-1
  fire.intensity=0;cloud.visible=on&&p>-.12&&p<1.23
  if(!cloud.visible)return
  let mouth=get('Muzzle',0,-.26,.39),dir=vec(0,-.35,1).normalize().applyQuaternion(nodes.Muzzle.getWorldQuaternion(new T.Quaternion()))
  if([1,11,16,19,20].includes(j)){cloud.visible=false;return}      // these breathe fire: lua.src.js
  let breath=false,s=1-Math.max(0,p-1)*4,fade=Math.min(1,(p+.12)*8,s)
  let wind=j==2||j==8||j==14, center=get('Spine')
  let src={3:mouth,4:get('Talon2_L'),5:get('Talon2_R'),6:get('Tail15'),9:get('Head',0,1.84,-.26),10:get('Hook1_L'),12:get('Tail15'),15:get('Claw2_R'),18:mouth}[j]
  if(breath){fire.position.copy(mouth);fire.intensity=20*fade}
  for(let i=0;i<count;i++){
   const x=rnd(i),y=rnd(i+count),z=rnd(i+count*2),phase=(x+time*1.85)%1,a=y*6.2832+time*.72,c=Math.cos(a),d=Math.sin(a)
   let v=vec(),w=0,r=.045+.06*x
   if(breath){
    let f=j==16?Math.max(0,p)*1.25:phase*Math.min(1,Math.max(0,p)*3.8)
    let spread=(j==16?.48:.09+f*.86)*Math.sqrt(z)
    v.copy(mouth).addScaledVector(dir,5.3*f).add(vec(c*spread,d*spread+.65*f*f,(z-.5)*.47))
    w=(.1+.83*(1-phase))*fade;r=x>.07?.26+.55*y:.034
   }else if(src){
    v.copy(j==15&&i%2?get('Claw2_L'):src)
    v.add(vec(c*phase*1.35,(z-.3)*phase*2.32-.86*phase**2,d*phase*1.35))
    w=fade*(1-phase);r=.038+.085*y
   }else{
    const rad=(j==14?2.1:1.32+Math.max(0,p)*3.92)+z*.29
    v.set(center.x+c*rad,(wind?1.8+1.54*Math.sin(a+p*3):.028)+x*x*(j==19?2.4:wind?.45:.51),center.z+d*rad)
    w=fade*(1-x);r=.05+.21*z
   }
   v.toArray(pos,3*i);col[3*i]=w*(wind?.38:1);col[3*i+1]=w*(wind?.65:.10+.51*z);col[3*i+2]=w*(wind?1:.012+.11*x);size[i]=r
  }
  for(let a of Object.values(points.attributes))a.needsUpdate=true
 }
}

