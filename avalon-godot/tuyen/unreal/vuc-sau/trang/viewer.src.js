import * as T from 'three'
import {makeForces} from './luc.src.js'
import {makeSea} from './nuoc.src.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'
const $=id=>document.getElementById(id),stage=$('stage'),status=$('status'),qa=location.search.includes('qa')
const vec=(...x)=>new T.Vector3(...x)
const catalog=SKILLS, VL=window.VL,joints=VL.joints
async function load(){
 let file=new Uint8Array(VL.bytes),offset=0
 window.readArmor=s=>{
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
 delete window.readArmor
 status.textContent='Đang giải mã vật liệu và chuyển động…'
 const gltf=await new GLTFLoader().parseAsync(file.buffer,'')
 file=null
 return gltf
}
async function main(){
 let renderer=new T.WebGLRenderer({antialias:!qa,alpha:true,preserveDrawingBuffer:qa})
 stage.prepend(renderer.domElement)
 renderer.setPixelRatio(qa?1:Math.min(devicePixelRatio,1.65))
 renderer.toneMapping=T.NeutralToneMapping;renderer.toneMappingExposure=1;renderer.localClippingEnabled=true
 let scene=new T.Scene(),cam=new T.PerspectiveCamera(28,1,.05,260)
 const ctl=new OrbitControls(cam,renderer.domElement)
 ctl.minDistance=.5;ctl.maxDistance=90;ctl.enableDamping=true;ctl.dampingFactor=.13
 function resize(){
  let w=stage.clientWidth,h=stage.clientHeight;cam.aspect=w/h;cam.updateProjectionMatrix();renderer.setSize(w,h)
 }
 resize();addEventListener('resize',resize)
 const pmrem=new T.PMREMGenerator(renderer),env=new RoomEnvironment()
 scene.environment=pmrem.fromScene(env,.043).texture;scene.environmentIntensity=.85
 env.dispose();pmrem.dispose()
 const lights=[],lights0=[],shade=document.createElement('div');shade.style.cssText='position:absolute;inset:0;background:radial-gradient(circle at 50% 40%,#101a34,#030308 75%);opacity:0;pointer-events:none';stage.prepend(shade);let dim=0
 function light(x,y,z,c,i){let s=new T.DirectionalLight(c,i);s.position.set(x,y,z);scene.add(s);lights.push(s);lights0.push(i)}
 light(-6,9,7,0xfff1e2,1.9);light(7,5,3,0xb4c8ff,1.5);light(0,7,-6,0xd8b8ff,2.6)
 let g=await load(),model=g.scene;scene.add(model)
 let nodes={},skins=[],glowing=[];const ground=new T.Plane(vec(0,1,0),.03)
 model.traverse(o=>{
  if(o.isBone)nodes[o.name]=o
  if(o.isSkinnedMesh){o.frustumCulled=false;skins.push(o);if(o.material.map)o.material.map.anisotropy=4;o.material.clippingPlanes=[ground];if(/Gem|Eye/.test(o.material.name)){glowing.push(o.material);o.material.emissiveIntensity=/Eye/.test(o.material.name)?2.2:1.3}}
 })
 let sk=new T.SkeletonHelper(model)
 sk.material.depthTest=false;sk.material.transparent=true;sk.renderOrder=9;sk.visible=false;scene.add(sk)
 let marker=new T.Mesh(new T.SphereGeometry(1,14,10),new T.MeshBasicMaterial({color:0xffbb3d,depthTest:false,transparent:true}))
 marker.renderOrder=12;scene.add(marker)
 const floor=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({
   transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{k:{value:1}},
   vertexShader:'varying vec2 st;void main(){st=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 st;uniform float k;void main(){gl_FragColor=vec4(.012,.007,.011,.78*k*pow(max(0.,1.-dot(st,st)),3.));}'
 }))
 floor.rotation.x=-Math.PI/2;floor.scale.set(4.6,4.2,1);floor.position.set(0,-.007,0);scene.add(floor)
 // ground lines that run under it at the speed its feet are made for, so a slipping foot would show
 const speeds={Walk:SPEED.Walk,Run:SPEED.Run},lines=new T.Mesh(new T.PlaneGeometry(44,44),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{go:{value:0}},
   vertexShader:'varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
   fragmentShader:'varying vec3 w;uniform float go;float l(float x){float d=abs(fract(x)-.5);return 1.-smoothstep(0.,fwidth(x)*1.4,.5-d);}void main(){float a=max(l(w.x),l(w.z+go));gl_FragColor=vec4(.62,.74,.95,.15*a*(1.-smoothstep(5.,20.,length(w.xz))));}'}))
 lines.rotation.x=-Math.PI/2;lines.position.y=-.004;scene.add(lines)
 let m=new T.AnimationMixer(model),cur,ix=0,elapsed=0,run=!qa,frames=150,dirty,tracking=null
 const info=['Thở tại chỗ','Đi','Chạy','Trúng đòn','Choáng, khuỵu gối','Gục xuống']
 for(let [a,b,label] of [[0,6,'Cơ bản'],[6,23,'Giai đoạn 1'],[23,24,'Chuyển pha'],[24,26,'Giai đoạn 2']]){
  let group=document.createElement('optgroup');group.label=label
  for(let j=a;j<b;j++)group.append(new Option(j<6?info[j]:('0'+(j-5)).slice(-2)+' · '+catalog[j-6][1],j))
  $('clip').append(group)
 }
 for(let [name] of joints)$('joint').append(new Option(name,name))
 const pct=id=>+$(id).value/100,forces=makeForces({nodes,model,scene,camera:cam,canvas:renderer.domElement,orbit:ctl,info:VL,ui:{force:()=>pct('force'),damp:()=>pct('damp'),wind:()=>+$('wind').value/10,pin:()=>$('pin').checked,target:s=>$('target').textContent=s,moving:n=>$('moving').textContent=n?n+' khớp đang phản ứng':'Đang đứng yên theo hoạt ảnh'}})
 const tips={strike:'Nhấn vào bất kỳ chỗ nào trên mình nó.',pull:'Giữ một chỗ trên mình nó, kéo rồi thả.',look:'Di chuột, nó quay đầu nhìn theo.'}
 for(const e of document.querySelectorAll('[data-tool]'))e.onclick=()=>{forces.setMode(e.dataset.tool);$('tip').textContent=tips[e.dataset.tool];for(const q of document.querySelectorAll('[data-tool]'))q.classList.toggle('on',q===e)}
 for(const e of document.querySelectorAll('[data-kick]'))e.onclick=()=>forces.kick(e.dataset.kick)
 const knobs=()=>{$('wind').nextElementSibling.value=(+$('wind').value/10).toFixed(1).replace('.',',');for(const id of ['force','damp'])$(id).nextElementSibling.value=$(id).value+'%'};for(const id of ['force','damp','wind'])$(id).oninput=knobs
 $('calm').onclick=()=>{forces.reset();$('force').value=$('damp').value=100;$('wind').value=0;$('pin').checked=true;knobs()}
 let bone=nodes.TentA2_L,prevRot=null
 function undo(){if(prevRot)bone.quaternion.copy(prevRot);prevRot=null}
 function setBone(name){
  undo();bone=nodes[name];$('joint').value=name;$('bend').value=0;$('deg').textContent='0°'
  let d=joints.find(q=>q[0]===name)
  $('detail').textContent=d[1]?'Xương cha '+d[1]+' · '+Number(d[2]).toLocaleString('vi-VN')+' đỉnh chịu ảnh hưởng.':'Điều khiển toàn bộ mô hình.'
  if(tracking)focus()
 }
 setBone('TentA2_L')
 function play(v){run=v;$('play').textContent=v?'Tạm dừng':'Phát'}
 const flames=makeSea(scene,nodes,catalog,VL);let reach=[]
 function choose(j){
  forces.reset();undo();ix=j;elapsed=0;tracking=null
  if(cur)cur.stop()
  cur=m.clipAction(g.animations[j]).reset()
  cur.clampWhenFinished=true;cur.setLoop(T.LoopOnce,1);cur.play();frames=Math.round(cur.getClip().duration*30)
  $('clip').value=j;$('time').max=frames
  const row=catalog[j-6]
  $('actionNote').textContent=row?(row.slice(5).join(',').replaceAll('"','')+'  ·  '+row[3]+'–'+row[4]):cur.getClip().name+'  ·  '+frames+' khung ở 30 hình/giây.'
  reach=flames.bake(j>5?j-5:0,frames,t=>{cur.paused=false;cur.time=Math.min(cur.getClip().duration-1e-6,t);m.update(0);model.updateMatrixWorld()});cur.time=0
  m.update(0);model.updateMatrixWorld()
 }
 choose(0);play(run)
 function place(t,d,dist){ctl.target.copy(t);cam.position.copy(t).addScaledVector(vec(...d).normalize(),dist);ctl.update()}
 const hulls=VL.hulls
 function fit(d){
  tracking=null
  let cloud=hulls[g.animations[ix].name],dir=vec(...d).normalize(),right=vec().crossVectors(cam.up,dir).normalize(),up=vec().crossVectors(dir,right)
  let t=Math.tan(cam.fov*Math.PI/360)*.90,s=t*cam.aspect
  let a=-Infinity,b=a,c=a,h=a
  for(let i=0;i<cloud.length;i+=3){
    let p=vec().fromArray(cloud,i).multiplyScalar(.001),z=p.dot(dir),x=p.dot(right),y=p.dot(up)
    a=Math.max(a,z+x/s);b=Math.max(b,z-x/s);c=Math.max(c,z+y/t);h=Math.max(h,z-y/t)
  }
  for(const q of reach){const z=q.dot(dir),x=q.dot(right),y=q.dot(up);a=Math.max(a,z+x/s);b=Math.max(b,z-x/s);c=Math.max(c,z+y/t);h=Math.max(h,z-y/t)}      // keep the effect in the picture
  place(right.multiplyScalar((a-b)*s/2).addScaledVector(up,(c-h)*t/2),d,Math.max(a+b,c+h)*.5)
 }
 function all(){fit([.62,.40,.85])}
 addEventListener('resize',()=>{if(!tracking)all()})
 function focus(){
  tracking=bone;let p=bone.getWorldPosition(vec()),small=/Index|Middle|Little|Thumb|Toe|Tent|Jaw/.test(bone.name)
  let d=small?2.0:/Hand|Arm|Elbow|Calf|Foot|Knee|Head/.test(bone.name)?3.4:5.5
  place(p,[bone.name.endsWith('_R')?-.79:.79,.14,.69],d*Math.max(1,1.06/cam.aspect))
 }
 const near=(name,p,d,dist)=>{if(ix!==0)choose(0);play(false);elapsed=0;setBone(name);cur.time=0;m.update(0);model.updateMatrixWorld();place(nodes[name].localToWorld(vec(...p)),d,dist*Math.max(1,1.06/cam.aspect))}
 for(let [title,fn] of [['Toàn thân',all],['Chính diện',()=>fit([0,.06,1])],['Mặt bên',()=>fit([1,.02,.02])],['Sau lưng',()=>fit([0,.10,-1])],['Từ trên',()=>fit([0,1,.2])],['Mặt',()=>near('Head',[0,-.10,.3],[.18,.10,1],2.5)],['Giáp vai',()=>near('Pauldron_L',[0,.02,0],[1,.25,.55],2.6)],['Bàn tay',()=>near('Hand_L',[.05,-.22,.05],[.8,.2,.8],2.2)],['Đai ốc',()=>near('Pelvis',[0,-.12,.3],[.1,.1,1],2.8)],['Cánh vây',()=>near('Chest',[0,.35,-.4],[.35,.2,-1],5.4)],['Bàn chân',()=>near('Foot_L',[0,-.2,.2],[.5,.45,1],2.4)],['Xúc tu',()=>{setBone('TentB2_L');focus()}]]){
  let e=document.createElement('button');e.textContent=title;e.onclick=()=>{tracking=null;fn()};$('views').append(e)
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
  ctl.update();floor.visible=cam.position.y>.35;lines.visible=cam.position.y>0;if(run)lines.material.uniforms.go.value+=delta*Number($('speed').value)*(speeds[cur.getClip().name]||0)
  const mood=flames.draw(elapsed,$('vfx').classList.contains('on'),cam);for(const q of glowing){const g=ix>5?mood.gold:0;q.emissive.setRGB(1-.45*g,1+1.1*g,1+.9*g);q.emissiveIntensity=(/Eye/.test(q.name)?2.2:1.3)*(1+1.6*g)}
  dim+=(mood.dim-dim)*(qa?1:Math.min(1,delta*8));lights.forEach((q,i)=>q.intensity=lights0[i]*(1-dim));scene.environmentIntensity=.60*(1-.8*dim);shade.style.opacity=dim
  floor.position.x=nodes.Pelvis.getWorldPosition(vec()).x;floor.position.z=nodes.Pelvis.position.z+.05;const up=Math.max(0,nodes.Pelvis.position.y-1.8);floor.material.uniforms.k.value=Math.max(0,1-up*.3-(nodes.Pelvis.position.y<0?1:0))
  renderer.render(scene,cam)
  if(!qa)requestAnimationFrame(draw)
 }
 draw(performance.now());status.remove()
 if(qa)window.thu={forces,nodes,cam,draw:ms=>draw(last+ms),ground:()=>{let y=9;for(const k in nodes)y=Math.min(y,nodes[k].getWorldPosition(vec()).y);return y},go(j,time){if(j!==ix)choose(j);elapsed=time},still(ms){last+=ms;forces.back();undo();cur.time=Math.min(cur.getClip().duration-1e-6,elapsed);m.update(0);prevRot=bone.quaternion.clone();forces.apply(ms/1000)}}
 if(qa)window.testArmor=(j,f,name)=>{
  if(j!==ix){choose(j);all()}
  elapsed=f*cur.getClip().duration
  if(name){setBone(name);focus();sk.visible=true;$('bend').value='12'}
  draw(performance.now())
  return [cur.getClip().name,Object.keys(nodes).length,skins.length,renderer.info.render.triangles,...nodes.Pelvis.getWorldPosition(vec()).toArray()]
 }
}
main().catch(e=>{status.textContent='Không nạp được mô hình. '+e.message;console.error(e)})
