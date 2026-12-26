import * as T from 'three'
import {makeForces} from './luc.src.js'
import {makeSoul} from './hon.src.js'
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
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05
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
  if(o.isSkinnedMesh){o.frustumCulled=false;skins.push(o);if(o.material.map)o.material.map.anisotropy=4;if(o.material.name.includes('Soul'))o.material.emissiveIntensity=2.6}
 })
 let sk=new T.SkeletonHelper(model)
 sk.material.depthTest=false;sk.material.transparent=true;sk.renderOrder=9;sk.visible=false;scene.add(sk)
 let marker=new T.Mesh(new T.SphereGeometry(1,14,10),new T.MeshBasicMaterial({color:0xffbb3d,depthTest:false,transparent:true}))
 marker.renderOrder=12;scene.add(marker)
 const floor=new T.Mesh(new T.PlaneGeometry(3.25,2.1),new T.ShaderMaterial({
   transparent:true,depthWrite:false,side:T.DoubleSide,
   vertexShader:'varying vec2 st;void main(){st=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 st;void main(){gl_FragColor=vec4(.012,.007,.011,.74*pow(max(0.,1.-dot(st,st)),3.));}'
 }))
 floor.rotation.x=-Math.PI/2;floor.position.set(0,-.007,0);scene.add(floor)
 // ground lines that run under the king at the speed its feet are made for, so a slipping foot would show
 const speeds={Walk:1.35,Run:4.3},lines=new T.Mesh(new T.PlaneGeometry(22,22),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{go:{value:0}},
   vertexShader:'varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
   fragmentShader:'varying vec3 w;uniform float go;float l(float x){float d=abs(fract(x)-.5);return 1.-smoothstep(0.,fwidth(x)*1.4,.5-d);}void main(){float a=max(l(w.x),l(w.z+go));gl_FragColor=vec4(.55,.86,.80,.16*a*(1.-smoothstep(3.,10.,length(w.xz))));}'}))
 lines.rotation.x=-Math.PI/2;lines.position.y=-.004;scene.add(lines)
 let m=new T.AnimationMixer(model),cur,ix=0,elapsed=0,run=!qa,frames=150,dirty,tracking=null
 const info=['Thở tại chỗ','Đi bộ','Chạy','Trúng đòn','Gục xuống']
 for(let [a,b,label] of [[0,5,'Cơ bản'],[5,25,'Kỹ năng']]){
  let group=document.createElement('optgroup');group.label=label
  for(let j=a;j<b;j++)group.append(new Option(j<5?info[j]:('0'+(j-4)).slice(-2)+' · '+catalog[j-5][1],j))
  $('clip').append(group)
 }
 for(let [name] of joints)$('joint').append(new Option(name,name))
 const pct=id=>+$(id).value/100,forces=makeForces({nodes,model,scene,camera:cam,canvas:renderer.domElement,orbit:ctl,ui:{force:()=>pct('force'),wind:()=>pct('wind'),damp:()=>pct('damp'),pin:()=>$('pin').checked,target:s=>$('target').textContent=s,moving:n=>$('moving').textContent=n?n+' khớp đang phản ứng':'Đang đứng yên theo hoạt ảnh'}})
 const tips={strike:'Nhấn vào bất kỳ chỗ nào trên người Vua.',pull:'Giữ một chỗ trên người Vua, kéo rồi thả.',look:'Di chuột, ông ta nhìn theo.'}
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
 const flames=makeSoul(scene,nodes,catalog);let reach=[]
 function choose(j){
  forces.reset();undo();ix=j;elapsed=0;tracking=null
  if(cur)cur.stop()
  cur=m.clipAction(g.animations[j]).reset()
  cur.clampWhenFinished=true;cur.setLoop(T.LoopOnce,1);cur.play();frames=Math.round(cur.getClip().duration*30)
  $('clip').value=j;$('time').max=frames
  const row=catalog[j-5]
  $('actionNote').textContent=row?(row.slice(5).join(',').replaceAll('"','')+'  ·  '+row[3]+'–'+row[4]):cur.getClip().name+'  ·  '+frames+' khung ở 30 hình/giây.'
  reach=flames.bake(j>4?j-4:0,frames,t=>{cur.paused=false;cur.time=Math.min(cur.getClip().duration-1e-6,t);m.update(0);model.updateMatrixWorld()});cur.time=0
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
 function all(){fit([.52,.085,.85])}
 addEventListener('resize',()=>{if(!tracking)all()})
 function focus(){
  tracking=bone;let p=bone.getWorldPosition(vec()),small=/Eye|Thumb|Little|Ring|Index|Middle/.test(bone.name)
  let d=small?.68:/Toe|Foot|Hand|Chain|Elbow|Knee/.test(bone.name)?1.52:/Head|Jaw|Neck/.test(bone.name)?1.92:2.95
  place(p,[bone.name.endsWith('_R')?-.79:.79,.14,.69],d*Math.max(1,1.06/cam.aspect))
 }
 const near=(name,p,d,dist)=>{if(ix!==0)choose(0);play(false);elapsed=0;setBone(name);cur.time=0;m.update(0);model.updateMatrixWorld();place(nodes[name].localToWorld(vec(...p)),d,dist*Math.max(1,1.06/cam.aspect))}
 for(let [title,fn] of [['Toàn thân',all],['Chính diện',()=>fit([0,0,1])],['Mặt bên',()=>fit([1,.02,.06])],['Sau lưng',()=>fit([0,.02,-1])],['Sọ và tóc',()=>near('Head',[0,.1,.062],[.29,.023,.97],1.81)],['Bàn tay',()=>near('Hand_L',[.106,-.224,0],[.13,.026,.99],1.41)],['Khuỷu tay',()=>{setBone('Elbow_L');focus()}],['Đầu gối',()=>{setBone('Knee_L');focus()}],['Giáp hông',()=>{setBone('Tasset1_L');focus()}],['Tà sau',()=>near('Shroud_b3',[0,0,0],[.35,.08,-.95],3.6)]]){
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
  flames.draw(elapsed,$('vfx').classList.contains('on'),cam)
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
  return [cur.getClip().name,Object.keys(nodes).length,skins.length,renderer.info.render.triangles,...nodes.Head.getWorldPosition(vec()).toArray()]
 }
}
main().catch(e=>{status.textContent='Không nạp được mô hình. '+e.message;console.error(e)})
