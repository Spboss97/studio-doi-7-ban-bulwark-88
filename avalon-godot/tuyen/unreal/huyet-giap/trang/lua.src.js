// Dragon fire. Where the mouth is and which way it points is read from the move first, picture by picture; every flame then flies on from where the mouth was when it left it.
// Nothing is remembered between pictures, so the time slider can be dragged both ways. Flames, smoke and embers are quads worked out on the graphics card.
import * as T from 'three'
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),FPS=30
const VERT=`
precision highp float;precision highp sampler2D;
attribute vec4 r;uniform sampler2D path;uniform float time,t0,t1,frames,speed,drag,spread,size,grow,life,lift,round,kind,gap;uniform vec3 nudge;
varying vec2 st;varying float age,seed,hot,high;varying float show;
vec3 at(float t,int row){float f=clamp(t*${FPS}.,0.,frames);int a=int(floor(f)),b=min(a+1,int(frames));return mix(texelFetch(path,ivec2(a,row),0).xyz,texelFetch(path,ivec2(b,row),0).xyz,fract(f));}
void main(){
 float L=life*(.62+.38*r.w),P=life*1.02,off=r.x*P,te=floor((time-off)/P)*P+off,a=time-te;age=a/L;seed=r.y*91.7+floor((time-off)/P)*7.13;st=position.xy*2.;show=step(age,1.)*step(t0,te)*step(te,t1);
 vec3 q=fract(sin(vec3(seed*12.99,seed*78.23,seed*37.72))*vec3(43758.5,22578.1,19642.3)),m=at(te,0),d=normalize(at(te,1));
 vec3 e1=normalize(cross(d,vec3(.03,1.,.02))),e2=cross(d,e1);float u=q.x*6.2832,w=sqrt(q.y);
 vec3 cone=normalize(d+(e1*cos(u)+e2*sin(u))*w*spread),ball=normalize(vec3(cos(u)*sqrt(4.*q.y*(1.-q.y)),q.y*2.-1.,sin(u)*sqrt(4.*q.y*(1.-q.y))));d=normalize(mix(cone,ball,round));
 float v=speed*(.72+.45*q.z)*mix(1.,1.15-.5*w,1.-round),far=v/drag*(1.-exp(-drag*a));
 vec3 p=m+d*far+nudge*exp(-a*7.);p.y+=lift*a*a;float sway=min(far*.055,.5)+.12*a;p+=sway*vec3(sin(seed+a*7.),.6*sin(seed*1.7+a*9.),cos(seed*2.3+a*6.));
 vec3 vel=d*v*exp(-drag*a)+vec3(0.,2.*lift*a,0.);float s=(size+grow*(1.-exp(-2.2*age)))*(.7+.6*r.z);
 float lie=kind>1.5?.03:s*.42,under=lie-p.y;hot=1.-smoothstep(0.,.55,far/max(speed*life*.55,.1));
 if(under>0.){vec2 o=normalize(d.xz*1.2+vec2(cos(seed),sin(seed))*.8+1e-4);p.xz+=o*under*.55;p.y=lie+(kind>1.5?0.:.32*q.y*(1.-exp(-under)));vel=vec3(o.x,.45,o.y)*2.;}      // the ground turns the flame aside
 high=p.y;
 vec4 c=viewMatrix*vec4(p,1.);vec2 g=(viewMatrix*vec4(vel,0.)).xy;float l=length(g);g=l>.001?g/l:vec2(0.,1.);float an=seed+a*(q.x-.5)*3.;
 float pull=kind>1.5?1.+min(l*.10,2.5):kind>.5?1.:1.+min(l*.05,.9)*(1.-age);vec2 k=position.xy;
 if(kind<.5||kind>1.5)k=g*k.y*pull+vec2(g.y,-g.x)*k.x;else k=mat2(cos(an),sin(an),-sin(an),cos(an))*k;
 c.xy+=k*2.*s*show*(kind>1.5?1.-age*.6:1.);c.z+=kind<.5?s*.25:0.;gl_Position=projectionMatrix*c;if(show<.5)gl_Position=vec4(2.,2.,2.,1.);
}`
const NOISE=`
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fb(vec2 p){return .55*n2(p)+.28*n2(p*2.1+7.)+.17*n2(p*4.3+13.);}`
const FRAG=`
precision highp float;varying vec2 st;varying float age,seed,hot,high;varying float show;uniform float kind,power,time;${NOISE}
vec3 ramp(float x){vec3 c=mix(vec3(.10,.004,.0),vec3(.86,.10,.008),smoothstep(.04,.34,x));c=mix(c,vec3(1.,.42,.045),smoothstep(.30,.58,x));c=mix(c,vec3(1.,.80,.30),smoothstep(.55,.82,x));return mix(c,vec3(1.,.97,.84),smoothstep(.82,1.08,x));}
void main(){
 float d=length(st);if(d>1.||show<.5)discard;
 if(kind>1.5){float x=pow(1.-d,1.6)*(1.-age*age)*(.6+.4*sin(time*31.+seed));gl_FragColor=vec4(ramp(.95-age*.5)*x*1.8*power,0.);}
 else if(kind>.5){float n=fb(st*1.7+seed),m=1.-smoothstep(.1,1.,d+(n-.5)*1.1),a=m*smoothstep(0.,.22,age)*pow(1.-age,1.4)*.15*power;gl_FragColor=vec4(mix(vec3(.24,.075,.03),vec3(.135,.12,.115),smoothstep(.05,.5,age))*a,a);}
 else{
  vec2 q=vec2(st.x*1.5,st.y*1.05)+seed*vec2(1.,.37);float n=fb(q+vec2(0.,-age*2.6)),n1=fb(q*2.3+vec2(n*1.6,-age*4.));
  float m=1.-smoothstep(.08,1.02,d+(n-.46)*1.15*(.45+age)+(n1-.5)*.42),burn=smoothstep(age*1.12-.28,age*1.12+.12,n*.72+n1*.42);m*=burn;
  float heat=m*(1.02-.72*age)+hot*.34*m-(1.-n1)*.12,a=m*smoothstep(0.,.05,age)*pow(1.-age,.7)*smoothstep(0.,.10,high);
  gl_FragColor=vec4(ramp(heat)*a*power,a*(.42+.25*age));
 }
}`
export function makeFire(scene,nodes,skills){
 const quad=new T.PlaneGeometry(1,1),group=new T.Group();scene.add(group)
 const rnd=(()=>{let s=7;return()=>(s=(s*16807)%2147483647)/2147483647})()
 function layer(kind,count,o){
  const g=new T.InstancedBufferGeometry();g.index=quad.index;g.setAttribute('position',quad.attributes.position);const a=new Float32Array(count*4);for(let i=0;i<a.length;i++)a[i]=rnd();g.setAttribute('r',new T.InstancedBufferAttribute(a,4));g.instanceCount=count
  const u={path:{value:null},nudge:{value:V()}};for(const [k,v] of Object.entries({time:0,t0:0,t1:1,frames:1,speed:15,drag:1.6,spread:.12,size:.13,grow:.9,life:.8,lift:1.2,round:0,kind,power:1,gap:0,...o}))u[k]={value:v}
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms:u,vertexShader:VERT,fragmentShader:FRAG,transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,toneMapped:false}));m.frustumCulled=false;m.renderOrder=[5,4,6][kind];group.add(m);return m
 }
 const glow=new T.Mesh(quad,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,toneMapped:false,uniforms:{power:{value:0},size:{value:1}},vertexShader:'varying vec2 st;uniform float size;void main(){st=position.xy*2.;vec4 c=viewMatrix*modelMatrix*vec4(0.,0.,0.,1.);c.xy+=position.xy*size;gl_Position=projectionMatrix*c;}',fragmentShader:'varying vec2 st;uniform float power;void main(){float d=max(0.,1.-length(st));gl_FragColor=vec4(vec3(1.,.36,.07)*pow(d,2.6)*power,0.);}'}));glow.frustumCulled=false;glow.renderOrder=7;scene.add(glow)
 const scorch=new T.Mesh(quad,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,toneMapped:false,uniforms:{power:{value:0},time:{value:0}},vertexShader:'varying vec2 st;varying vec2 w;void main(){st=position.xy*2.;vec4 p=modelMatrix*vec4(position,1.);w=p.xz;gl_Position=projectionMatrix*viewMatrix*p;}',fragmentShader:'varying vec2 st,w;uniform float power,time;'+NOISE+'void main(){float d=length(st),n=fb(w*1.6+vec2(0.,time*.5));gl_FragColor=vec4(vec3(1.,.26,.03)*pow(max(0.,1.-d),1.7)*(.35+n)*power,0.);}'}));scorch.rotation.x=-Math.PI/2;scorch.frustumCulled=false;scorch.renderOrder=3;scene.add(scorch)
 const near=new T.PointLight(0xff7424,0,16,1.6),low=new T.PointLight(0xff5a16,0,20,1.5);scene.add(near,low)
 const set={jet:[layer(1,240,{}),layer(0,1500,{}),layer(2,420,{})],ball:[layer(1,90,{}),layer(0,420,{}),layer(2,120,{})],burst:[layer(1,130,{}),layer(0,520,{}),layer(2,460,{})]},all=Object.values(set).flat()
 // speed m/s, how long a flame lives, how wide the cone opens; window in seconds comes from the skill's own striking window
 const plan={1:{speed:17,life:.80,spread:.13},11:{speed:15,life:.62,spread:.20,embers:3},19:{speed:18,life:.78,spread:.12},20:{speed:25,life:1.08,spread:.16,grow:1.5}},O=['Tongue'],tex=[]
 const dt=(rows,n)=>{const t=new T.DataTexture(new Float32Array(rows),n,2,T.RGBAFormat,T.FloatType);t.minFilter=t.magFilter=T.NearestFilter;t.needsUpdate=true;tex.push(t);return t}
 const mouth=()=>{const p=k=>V().setFromMatrixPosition(nodes[k].matrixWorld),o=p('Tongue'),d=p('Nose').add(p('Chin')).multiplyScalar(.5).sub(p('Throat')).normalize();return {o:o.addScaledVector(d,.22),d}}
 let now=null
 const around=r=>p=>[[r,0,0],[-r,0,0],[0,r,0],[0,0,r],[0,0,-r]].map(q=>p.clone().add(V(...q)))
 function put(ms,path,frames,o){ms.forEach((m,i)=>{const u=m.material.uniforms,k=o[i]||{};u.path.value=path;u.frames.value=frames;for(const q in k)u[q].value=k[q]})}
 function bake(skill,frames,pose){      // pose(t) puts the dragon where it is at t
  for(const t of tex.splice(0))t.dispose();now=null;const c=plan[skill];if(!c&&skill!==16)return []
  const M=[];for(let f=0;f<=frames;f++){pose(f/FPS);M.push(mouth())}const row=(a,k)=>a.flatMap(m=>[...m[k].toArray(),1]),a=skills[skill-1],t0=a[3]/FPS,t1=a[4]/FPS,path=dt([...row(M,'o'),...row(M,'d')],frames+1);now={skill,M,t0,t1,frames}
  if(c){const far=c.speed/1.6*(1-Math.exp(-1.6*c.life));now.far=far
   put(set.jet,path,frames,[{t0:t0+.12,t1:t1+.05,speed:c.speed*.62,life:c.life*2.1,spread:c.spread*1.5,size:.35,grow:(c.grow||.95)*1.7,lift:1.3,drag:1.7},{t0,t1,speed:c.speed,life:c.life,spread:c.spread,size:.13,grow:c.grow||.95,lift:.9,drag:1.6},{t0,t1:t1+.1,speed:c.speed*1.1,life:c.life*(c.embers?2.6:1.7),spread:c.spread*(c.embers?3:2),size:c.embers?.055:.035,grow:0,lift:c.embers?-3.1:-1.4,drag:c.embers?1.5:1.4}])
   return M.filter((m,i)=>i/FPS>=t0&&i/FPS<=t1&&i%4===0).map(m=>{const s=far*.72,p=m.o.clone().addScaledVector(m.d,s);if(p.y<0)p.addScaledVector(m.d,p.y/Math.min(-.05,m.d.y)*-1);return p}).flatMap(around(1.5))
  }
  const go=M[a[3]],v=15,hit=Math.min(1.15,go.d.y<-.02?(go.o.y-.35)/(-go.d.y*v):1.15),B=[];for(let f=0;f<=frames;f++){const s=Math.min(Math.max(0,f/FPS-t0),hit)*v;B.push({o:go.o.clone().addScaledVector(go.d,s),d:go.d.clone().multiplyScalar(-1)})}      // the ball
  const bp=dt([...row(B,'o'),...row(B,'d')],frames+1),end=go.o.clone().addScaledVector(go.d,hit*v),E=[{o:end,d:V(0,1,0)},{o:end,d:V(0,1,0)}],ep=dt([...row(E,'o'),...row(E,'d')],2);Object.assign(now,{hit:t0+hit,end,B})
  const all0={t0,t1:t0+hit};put(set.ball,bp,frames,[{...all0,speed:1.2,life:1.0,spread:.6,size:.3,grow:.8,round:.6,lift:1},{...all0,speed:2.6,life:.42,spread:.7,size:.42,grow:.25,round:.75,lift:.6,drag:2},{...all0,speed:4,life:.8,spread:1,size:.04,grow:0,round:.8,lift:-2.4}])
  const x={t0:now.hit,t1:now.hit+.16};put(set.burst,ep,1,[{...x,t1:x.t1+.2,speed:5,life:1.7,size:.7,grow:2.3,round:1,lift:1.5,drag:2.2},{...x,speed:11,life:.72,size:.35,grow:1.5,round:1,lift:1.6,drag:3.2},{...x,speed:15,life:1.25,size:.05,grow:0,round:1,lift:-4.2,drag:1.6}])
  put(set.jet,path,frames,[{t0:9e3,t1:9e3},{t0:t0-.42,t1:t0+.03,speed:1.6,life:.30,spread:.8,size:.12,grow:.22,round:.5,lift:.8,drag:2},{t0:t0-.42,t1:t0+.05,speed:3.5,life:.5,spread:1.,size:.028,grow:0,round:.7,lift:-1,drag:2}]);return [end].flatMap(around(3))
 }
 function draw(t,on,force=1){
  const go=!!now&&on;group.visible=go;near.intensity=low.intensity=0;glow.visible=scorch.visible=false;if(!go)return
  const ball=now.skill===16;set.jet.forEach(m=>m.visible=true);[...set.ball,...set.burst].forEach(m=>m.visible=ball)
  const live=mouth(),i=Math.min(t*FPS,now.frames),a=now.M[Math.floor(i)],b=now.M[Math.ceil(i)],w=i%1,was=a.o.clone().lerp(b.o,w),shift=live.o.clone().sub(was),flick=.86+.14*Math.sin(t*47)+.10*Math.sin(t*83+1)
  for(const m of all){m.material.uniforms.time.value=t;m.material.uniforms.nudge.value.copy(set.jet.includes(m)?shift:V())}
  const soft=(a,b,c,d)=>Math.min(1,Math.max(0,(t-a)/(b-a)))*Math.min(1,Math.max(0,(d-t)/(d-c)));let k=soft(now.t0,now.t0+.15,now.t1,now.t1+.3)
  if(!ball){
   near.position.copy(live.o).addScaledVector(live.d,1.1);near.intensity=95*k*flick;glow.position.copy(live.o).addScaledVector(live.d,.35);glow.visible=k>0;glow.material.uniforms.power.value=.75*k*flick;glow.material.uniforms.size.value=3.4
   const s=live.d.y<-.03?live.o.y/-live.d.y:99,g=k*Math.max(0,1-Math.max(0,s-now.far*.8)/(now.far*.6)),reach=Math.min(s,now.far);low.position.copy(live.o).addScaledVector(live.d,reach*.86);low.position.y=Math.max(low.position.y,.9);low.intensity=110*k*flick
   scorch.visible=g>.01;scorch.position.copy(live.o).addScaledVector(live.d,s);scorch.position.y=.012;scorch.scale.setScalar(7.5);scorch.material.uniforms.power.value=.85*g*flick;scorch.material.uniforms.time.value=t
  }else{
   const c=soft(now.t0-.42,now.t0,now.t0,now.t0+.06),f=t>=now.t0&&t<now.hit?1:0,x=t>=now.hit?Math.exp(-(t-now.hit)*4.2):0,B=now.B[Math.min(now.frames,Math.round(t*FPS))];glow.visible=true;glow.position.copy(f?now.B[Math.floor(i)].o.clone().lerp(now.B[Math.ceil(i)].o,w):x?now.end:live.o);glow.material.uniforms.power.value=f?.95*flick:x?1.5*x:.8*c;glow.material.uniforms.size.value=f?3.6:x?11*(1.2-x*.5):2.2;glow.visible=c+f+x>.01
   near.position.copy(glow.position);near.position.y+=.4;near.intensity=(f?90:x?330*x:55*c)*flick;scorch.visible=x>.01;scorch.position.set(now.end.x,.012,now.end.z);scorch.scale.setScalar(9);scorch.material.uniforms.power.value=1.3*x;scorch.material.uniforms.time.value=t
  }
 }
 return {bake,draw,has:s=>s in plan||s===16}
}
