const frames=[[0,2,205,233],[430,61,219,175],[653,2,195,230],[851,10,197,224],[1049,11,205,232],[0,246,241,238],[248,252,259,228],[492,250,218,247],[715,280,270,207],[950,252,304,226],[0,492,266,254],[269,485,234,254],[480,545,272,196],[762,490,222,249],[990,495,264,243],[0,747,236,247],[239,749,244,244],[488,743,225,254],[719,745,271,250],[996,750,258,248],[1,1003,226,249],[230,1007,284,241],[523,1003,213,247],[754,1005,235,249],[997,1026,257,218],[211,1,217,239]];
const art={},cvs=document.querySelector('#arena'),ctx=cvs.getContext('2d',{alpha:false});
async function initialize(){
 await Promise.all(Object.keys(PNG).map(async k=>{let i=new Image();i.src=PNG[k];await i.decode();art[k]=i}));
 document.documentElement.style.setProperty('--cover','url("'+URL.createObjectURL(new Blob([Uint8Array.from(atob(PNG.cover.split(',')[1]),a=>a.charCodeAt(0))],{type:'image/png'}))+'")')
}
function character(c,k,x,y,h,dir=1){
 let royal=k>=13&&k<=22,[sx,sy,sw,sh]=royal?royalFrames[k-13]:frames[k],w=sw*h/sh;
 c.save();c.translate(x,y);c.scale(royal?-dir:dir,1);if(k>0&&k<=12)c.drawImage(unitTile(k),-w/2,-h,w,h);
 else c.drawImage(royal?art.boss:art.units,sx,sy,sw,sh,-w/2,-h,w,h);
 c.restore()
}
function tokens(){document.querySelectorAll('canvas[data-unit]').forEach(canvas=>{let c=canvas.getContext('2d');c.clearRect(0,0,canvas.width,canvas.height);let k=+canvas.dataset.unit,f=k>=13&&k<=22?royalFrames[k-13]:frames[k];character(c,k,canvas.width/2,canvas.height-2,Math.min(canvas.height-5,(canvas.width-4)*f[3]/f[2]))})}
function circle(x,y,r,fill,edge,w=2,ratio=1){
 ctx.beginPath();ctx.ellipse(x,y,r,r*ratio,0,0,TAU);
 if(fill){ctx.fillStyle=fill;ctx.fill()}if(edge){ctx.lineWidth=w;ctx.strokeStyle=edge;ctx.stroke()}
}
function label(x,y,s,color='#fff7d2',size=16){
 // Resolve skill, phase, loot and boss labels at draw time. Language
 // changes can occur halfway through a cast or a floating loot message.
 const text=typeof tr==='function'&&/[A-Za-zÀ-ỹ]/u.test(s)?tr(String(s)):String(s);
 ctx.textAlign='center';ctx.font='bold '+size+'px "Segoe UI",Arial,sans-serif';
 ctx.lineWidth=3.6;ctx.strokeStyle='#091123';
 if(text.length>5){
  const edge=-ctx.getTransform().e;
  if(x<edge||x>edge+W)return;
  const pad=ctx.measureText(text).width*.5+6;
  x=clamp(x,edge+pad,edge+W-pad)
 }
 ctx.strokeText(text,x,y);ctx.fillStyle=color;ctx.fillText(text,x,y)
}
let terrain=null;
function arenaCamera(e){
 const box=e.bounds||{w:W,h:H};
 return {x:Math.round(clamp(e.hero.x-W/2,0,box.w-W)),y:Math.round(clamp(e.hero.y-H/2,0,box.h-H)),w:W,h:H}
}
function minimap(e,cam){
 const w=180,h=w*e.bounds.h/e.bounds.w,x=W-w-14,y=H-h-14,X=q=>x+q*w/e.bounds.w,Y=q=>y+q*h/e.bounds.h;
 ctx.save();if(cam.x+W-224<e.hero.x&&cam.y+H-146<e.hero.y)ctx.globalAlpha=.28;
 ctx.fillStyle='#061220d5';ctx.strokeStyle='#dfc889ab';ctx.lineWidth=1.3;
 ctx.beginPath();ctx.roundRect(x-4,y-4,w+8,h+8,6);ctx.fill();ctx.stroke();
 ctx.strokeStyle='#99accc40';ctx.lineWidth=.7;
 for(let i=1;i<3;i++){ctx.beginPath();ctx.moveTo(x+i*w/3,y);ctx.lineTo(x+i*w/3,y+h);ctx.moveTo(x,y+i*h/3);ctx.lineTo(x+w,y+i*h/3);ctx.stroke()}
 ctx.fillStyle='#73dfbb33';ctx.strokeStyle='#d6f8f5be';ctx.lineWidth=1;
 ctx.fillRect(X(cam.x),Y(cam.y),w*W/e.bounds.w,h*H/e.bounds.h);ctx.strokeRect(X(cam.x),Y(cam.y),w*W/e.bounds.w,h*H/e.bounds.h);
 for(let m of e.mon)if(m.hp>0){
  let spent=e.rec.seen[m.i];ctx.fillStyle=spent?'#738397':m.ranged?'#80e8f8':'#ffb36b';
  let size=spent?1.6:m.engaged?3.1:2.4;ctx.fillRect(X(m.x)-size/2,Y(m.y)-size/2,size,size)
 }
 for(let d of e.rec.bonus||[])gem(ctx,X(d.x),Y(d.y),2.8,d.kind==='orb'?'#78ffff':'#81ff86');
 for(let d of e.rec.drops)gem(ctx,X(d.x),Y(d.y),4.8,'#ffe46c');
 ctx.translate(X(e.hero.x),Y(e.hero.y));ctx.rotate(e.hero.aim);
 ctx.beginPath();ctx.moveTo(6,0);ctx.lineTo(-5,-4);ctx.lineTo(-3,0);ctx.lineTo(-5,4);ctx.closePath();
 ctx.fillStyle='#fff';ctx.strokeStyle='#073453';ctx.lineWidth=1.6;ctx.stroke();ctx.fill();ctx.restore()
}
function trackingCue(e,cam){
 if(e.boss||e.rec.first>=132)return;
 let target=null,range=Infinity;
 for(let m of e.mon)if(m.hp&&!e.rec.seen[m.i]){
  let d=dist(e.hero,m);if(d>=range)continue;range=d;target=m
 }
 if(!target)return;
 let dx=target.x-cam.x,dy=target.y-cam.y;
 if(dx>15&&dy>48&&dx<W-18&&dy<H-18)return;
 let x=e.hero.x-cam.x,y=e.hero.y-cam.y,a=Math.atan2(dy-y,dx-x),ux=Math.cos(a),uy=Math.sin(a);
 let f=Math.min(Math.abs(ux)<1e-8?Infinity:(ux>0?W-34-x:33-x)/ux,Math.abs(uy)<1e-8?Infinity:(uy>0?H-34-y:33-y)/uy);
 if(!Number.isFinite(f)||f<0)return;
 let cx=x+ux*f,cy=y+uy*f;
 if(cx>W-214&&cy>H-135){cx=Math.min(W-210,cx);cy=Math.min(H-136,cy)}
 ctx.save();ctx.translate(cx,cy);ctx.rotate(a);circle(0,0,15,'#071622cd','#f5ce89',1.3);
 ctx.beginPath();ctx.moveTo(8,0);ctx.lineTo(-5,7);ctx.lineTo(-2,0);ctx.lineTo(-5,-7);ctx.closePath();ctx.fillStyle='#ffe6a3';ctx.fill();ctx.restore()
}
function backdrop(e){
 let c=document.createElement('canvas');c.width=e.bounds.w;c.height=e.bounds.h;
 const big=c.width>W;
 let g=c.getContext('2d'),chapter=e.def.chapter,seed=seedRand(e.def.seed),cell=[0,0,1,2,1,2,1,2,3,2,3][chapter];
 if(e.def.beat===10)cell=[0,0,1,3,1,2,1,2,3,2,3][chapter];
 let pic=art.fields,w=pic.width/2,h=pic.height/2,crop=4+(e.def.beat%4)*3;
 let source=document.createElement('canvas');source.width=w;source.height=h;
 let p=source.getContext('2d');
 p.filter='hue-rotate('+([0,-8,12,20,27,-10,-22,4,14,-17,0][chapter]+(e.def.beat-5)*2)+'deg) brightness(.89)';
 p.drawImage(pic,cell%2*w+crop,Math.floor(cell/2)*h+crop,w-2*crop,h-2*crop,0,0,w,h);
 // Reflect only the inner paving into the adjacent courtyards, with continuous
 // stones at the seams. The outer walls frame the field instead of cutting it.
 if(big){
  let sx=[w*.09,w*.91],sy=[h*.236,h*.875];
  for(let row=0;row<3;row++)for(let col=0;col<3;col++){
   let startX=sx[0],endX=sx[1],startY=sy[0],endY=sy[1];
   if(col===0)endX=w;if(col===2)startX=0;
   if(row===0)endY=h;if(row===2)startY=0;
   g.save();g.translate(col*W+(col===1?0:W),row*H+(row===1?0:H));
   g.scale(col===1?1:-1,row===1?1:-1);
   g.drawImage(source,startX,startY,endX-startX,endY-startY,0,0,W,H);g.restore()
  }
  // Restore the horizon and parapet with a feathered edge.
  for(let j=0;j<2;j++){
   let edge=document.createElement('canvas');edge.width=W;edge.height=132;
   let border=edge.getContext('2d');
   border.drawImage(source,0,j?h-100:0,w,100,0,0,W,132);
   let fade=border.createLinearGradient(0,j?132:0,0,j?0:132);fade.addColorStop(0,'#000');fade.addColorStop(.52,'#000');fade.addColorStop(1,'#0000');
   border.globalCompositeOperation='destination-in';border.fillStyle=fade;border.fillRect(0,0,W,132);
   for(let i=0;i<3;i++){g.save();g.translate(i*W+(i%2?W:0),j?c.height-132:0);g.scale(i%2?-1:1,1);g.drawImage(edge,0,0);g.restore()}
  }
  for(let q=0;q<9;q++){
   let a=(q%3+.5)*W,b=(Math.floor(q/3)+.5)*H;
   let tone=houseColors[(chapter+q)%11],glow=g.createRadialGradient(a,b,0,a,b,498);
   glow.addColorStop(0,tone+'26');glow.addColorStop(1,tone+'00');g.fillStyle=glow;g.fillRect(a-498,b-498,996,996);
   g.save();g.translate(a,b);g.scale(1,.66);g.rotate((e.def.id*.33+q*.12)%TAU);
   g.strokeStyle='#cfd79949';g.lineWidth=1.4;
   for(let r of [94,104]){g.beginPath();g.arc(0,0,r,0,TAU);g.stroke()}
   for(let j=0;j<30;j++){g.rotate(TAU/30);gem(g,0,99,j%5===0?9:3,tone+'7e',4)}
   g.restore()
  }
 }else g.drawImage(source,0,0,W,H);
 for(let i=0;i<(big?1460:130);i++){g.fillStyle=i%2?'#d1e8c62f':'#020b225b';g.fillRect(40+seed()*(c.width-80),50+seed()*(c.height-85),1+3*seed(),1+seed())}
 for(let q of e.blocks){
  let x=q.x,y=q.y,r=q.r;
  g.fillStyle='#07081970';g.beginPath();g.ellipse(x,y+5,r+11,r*.68,0,0,TAU);g.fill();
  for(let i=0;i<3;i++){
   const a=r-i*4;g.fillStyle='#1a2434';g.fillRect(x-a,y-4-i*10,a*2,12);g.fillStyle='#5e6763';g.fillRect(x-a,y-7-i*10,a*2,4);
   g.fillStyle='#bfb487';g.fillRect(x-a*.76,y-7-i*10,a*1.25,1)
  }
  g.fillStyle='#1e2935';g.fillRect(x-r*.45,y-58,r*.9,35);g.fillStyle='#515864';g.fillRect(x-r*.45,y-58,6,35);
  g.fillStyle='#b8b399';g.fillRect(x-r*.46,y-59,r*.92,4);g.fillStyle='#dbc58c';g.fillRect(x-1,y-50,3,19);g.fillRect(x-6,y-44,13,2);
  g.fillStyle='#324a43';for(let j=0;j<23;j++)g.fillRect(x-r+2*seed()*r,y-seed()*17,4,4)
 }
 terrain=c
}
function drawArena(e){
 let cam=arenaCamera(e),opt=typeof displayOptions==='function'?displayOptions():{damage:true,effects:true,minimap:true};
 if(!terrain||terrain.width!==e.bounds.w||terrain.height!==e.bounds.h)backdrop(e);
 ctx.drawImage(terrain,cam.x,cam.y,W,H,0,0,W,H);
 ctx.save();ctx.translate(-cam.x,-cam.y);
 const h=e.hero,t=e.age,inFrame=(m,pad=85)=>m.x>=cam.x-pad&&m.x<=cam.x+W+pad&&m.y>=cam.y-pad&&m.y<=cam.y+H+pad*1.8;
 const visible=e.mon.filter(m=>inFrame(m,m.boss?260:95)||(!m.hp&&inFrame({x:m.sx,y:m.sy},26)));
 if(opt.effects)
 for(let i=0;i<36;i++)circle(cam.x+(i*197+Math.sin(t/3200+i)*28+40)%W,cam.y+(i*83+H-t*.013%H)%H,1.6,'#fbe48d88');
 groundFX(e);
 for(const z of e.zones){
  if(z.angle!=null){drawLane(z);continue}
  circle(z.x,z.y,z.r,'#d8414537','#f09372',1.6);
  circle(z.x,z.y,z.r*(1-z.t/z.max),'#ed3e4350','#ffca9c')
 }
 for(let m of visible){
  if(!m.hp){
   if(m.boss)continue;
   let t=Math.ceil((m.deadAt+300000-e.now)/1000);
   if(m.deathAge!=null&&e.age-m.deathAge<440){
    let a=ease((e.age-m.deathAge)/440);
    ctx.save();ctx.globalAlpha=1-a;articulated(ctx,e,m,m.kind+1,m.x,m.y+8,48+m.r*.64,m.facing||1);ctx.restore();
    if(opt.effects)for(let i=0;i<4;i++)gem(ctx,m.x+Math.sin(m.i+i)*a*28,m.y-a*56-5,4*(1-a),houseColors[m.variant])
   }
   if(!e.boss&&t<=30)circle(m.sx,m.sy,12,'#09142275','#acb8bb88',1,.55);
   if(t<=20&&t>0)label(m.sx,m.sy-9,t+'s','#bcecd6',14);continue
  }
  if(m.wind>0){
   let ray=['charge','leap','rush','swoop','trample','feather','kite','pierce','double','fan','dragon','lance','spit','wisp'].includes(m.skill);
   if(!m.boss&&!m.ranged&&!ray){
    let progress=1-m.wind/m.delay,r=['sonic','talons','chill','hunger','howl','bulwark','scythe'].includes(m.skill)?151:78;
    ctx.beginPath();ctx.moveTo(m.x,m.y);ctx.arc(m.x,m.y,r,m.aim-1,m.aim+1);ctx.closePath();ctx.fillStyle='#f1483444';ctx.fill();
    ctx.beginPath();ctx.arc(m.x,m.y,r*progress,m.aim-1,m.aim+1);ctx.lineWidth=2;ctx.strokeStyle='#ffb083';ctx.stroke()
   }
   if(ray){let span=m.boss||m.ranged?382:m.skill==='charge'||m.skill==='trample'?266:211;ctx.save();ctx.translate(m.x,m.y);ctx.rotate(m.aim);ctx.fillStyle='#f24b4538';ctx.fillRect(0,-12,span,24);ctx.fillStyle='#ffc294bb';ctx.fillRect(0,-1,span,2);ctx.restore()}
   circle(m.x,m.y,m.r+8,'#ff734559','#ffc5a2',2,.72);
   if(['curse','venom','web','hammer','quake','cocoon','rain','geyser','mire','snare','thorns','chill','shade'].includes(m.skill))circle(m.target.x,m.target.y,36,'#ff494922','#f28178',1.8)
  }
 }
 let hue={amber:'#ffcf74',aqua:'#77f5ff',violet:'#c2a4ff'}[e.conf.S06.aura];
 circle(h.x,h.y,30,'#ffbd4f28',hue,2,.54);
 if(h.ifr>0)circle(h.x,h.y-20,37,'#bef6ff1b','#c3fcffaf',2);
 const u=visible.filter(m=>m.hp>0).concat(h).sort((a,b)=>a.y-b.y);
 for(let m of u){
  let self=m===h,big=m.boss,x=m.x,y=m.y,ht=self?78:big?147:49+m.r*.68+(m.variant===10?6:0);
  if(!self&&(!m.facing||Math.abs(Math.cos(m.aim))>.13))m.facing=Math.cos(m.aim)>0?1:-1;
  let facing=self?m.face:m.facing;
  let foot=y+9;
  if(!self&&!big){
   const hue=m.ranged?'#8ce1fa':'#ffb771',a=m.aim;
   if(m.engaged)circle(x,y+2,m.r+10,null,hue+'a7',1.6,.51);
   if(m.guard)circle(x,y-25,34,'#6598ee26','#a5eeffb9',1.8);
   if(m.dash>0&&opt.effects)for(let i=1;i<5;i++)circle(x-i*10*Math.cos(a),y-11-i*10*Math.sin(a),14-i*2,moteHue+'50');
   if(m.skill&&m.struck!=null&&e.age-m.struck<300&&!m.ranged&&!m.dash){
    let progress=(e.age-m.struck)/300;
    ctx.save();ctx.translate(x,y-9);ctx.rotate(a);ctx.globalAlpha=1-progress;
    ctx.beginPath();ctx.arc(0,0,54+progress*41,-1.11+progress*.7,1.11+progress*.7);ctx.lineWidth=5;ctx.strokeStyle=hue;ctx.stroke();ctx.restore()
   }
  }
  let n=self?(e.conf.S06.cloak==='gold'?25:0):m.kind+1;
  circle(x,y+5,m.r+9,'#04051590',null,0,.44);
  ctx.save();
  
  if(m.flash>0)ctx.filter='brightness(180%)';else if(self&&e.conf.S06.cloak==='red')ctx.filter='sepia(.5) saturate(1.7)';
  articulated(ctx,e,m,n,x,foot,ht,facing,bonesOn);ctx.restore();
  if(!self){
   if(foot-(m.lift||0)<cam.y+14)continue;
   let width=big?96:39,cy=Math.max(cam.y+13,foot-ht-11-(m.lift||0)-(!big&&[5,8].includes(m.kind)?10:0));
   ctx.fillStyle='#130f1c';ctx.fillRect(x-width/2-1,cy-1,width+2,7);
   ctx.fillStyle=big?'#ffb461':'#ee7167';ctx.fillRect(x-width/2,cy,width*m.hp/m.max,4.5);
   if(!big){
    let col=e.rec.seen[m.i]?'#9aa7b0':m.ranged?'#92e7ff':'#ffb458';
    if(m.ranged)gem(ctx,x-width/2-6,cy+2,4.7,col);
    else{ctx.beginPath();ctx.moveTo(x-width/2-10,cy+5);ctx.lineTo(x-width/2-6,cy-2);ctx.lineTo(x-width/2-2,cy+5);ctx.closePath();ctx.fillStyle=col;ctx.fill()}
   }
   if(m.wind>0)label(x,cy-5,big?'!':SKILL_TITLES[m.skill]||'!','#ffd17d',big?20:13);
   if(big&&m.plated)circle(x,y-35,62,'#32739926','#8dddff',3);
   if(big)label(x,cy-17,BOSSES[m.id-1]+'  ·  '+m.stage,'#ffe5ab',15)
  }else{
   ctx.fillStyle='#fff3aa';ctx.beginPath();ctx.moveTo(x-6,foot-ht-14);ctx.lineTo(x,foot-ht-6);ctx.lineTo(x+6,foot-ht-14);ctx.fill()
  }
 }
 for(let p of e.shot){
  if(!inFrame(p,32))continue;
  if(p.owner?.kind===2){ctx.save();ctx.translate(p.x,p.y);ctx.rotate(Math.atan2(p.dy,p.dx));
   ctx.fillStyle='#35172d';ctx.fillRect(-20,-3,25,6);ctx.fillStyle='#ffc59c';ctx.fillRect(-19,-1,25,2);gem(ctx,5,0,8,'#fdeec3');ctx.restore();continue}
  circle(p.x,p.y,p.r+5,'#ff575053');circle(p.x,p.y,p.r,p.slow?'#a578fc':'#fa553a','#ffcd9f',1.5);circle(p.x,p.y,p.r*.48,'#fff6bf')}
 for(let f of e.fx){
  if(!inFrame(f,240)||(!opt.damage&&(f.type==='ouch'||f.type==='hit')))continue;
  let a=f.ttl/f.life;ctx.save();ctx.globalAlpha=Math.min(1,a*1.6);
  if(f.type==='impact'){showImpact(e,f,a)}else if(f.msg){label(f.x,f.y-54-(1-a)*43,f.msg,f.type==='heal'?'#81f2b8':f.type==='ouch'?'#ff8884':'#fff3c6',f.type==='hit'?17:21)}
  else if(f.type==='slash'){
   ctx.beginPath();ctx.arc(f.x,f.y,f.r*(.95-a*.13),f.angle-1.3,f.angle+1.35);ctx.strokeStyle=hue;ctx.lineWidth=5*a;ctx.stroke();
   ctx.beginPath();ctx.moveTo(f.x,f.y-12);ctx.lineTo(f.x+Math.cos(f.angle)*108,f.y+Math.sin(f.angle)*108);ctx.strokeStyle='#ffedd1';ctx.lineWidth=3;ctx.stroke()
  }else circle(f.x,f.y,f.r*(1-a*.74),null,f.type==='pulse'?'#ff8f6a':hue,2+3*a);
  ctx.restore()
 }

 ctx.restore();
 if(e.bounds.w>W){
  if(opt.minimap)minimap(e,cam);
  trackingCue(e,cam)
 }
}
