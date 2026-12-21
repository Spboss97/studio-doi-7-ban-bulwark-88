'use strict';
// Parse only. Never execute project source while checking the release artifact.
const {readFileSync}=require('node:fs');
const {parse}=require('./vendor/parser/lib/index.js');
const report={tool:'@babel/parser',version:'7.28.5',errors:[]};
try{
 const html=readFileSync(process.argv[2],'utf8');
 const scripts=Array.from(html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi));
 if(scripts.length!==1||scripts[0][1].trim())throw Error('Expected one inline offline script');
 const [block,attrs,body]=scripts[0],skeleton=html.replace(block,'');
 const tree=parse(body,{sourceType:'script',strictMode:true,attachComment:false});
 const list=tree.program.body;
 const fns=list.filter(x=>x.type==='FunctionDeclaration').map(x=>x.id.name);
 const vars=list.flatMap(x=>x.type==='VariableDeclaration'?x.declarations:[]);
 const images=vars.find(d=>d.id.name==='PNG')?.init;
 const expect=(value,msg)=>{if(!value)report.errors.push(msg)};
 report.functionCount=fns.length;
 report.inlinePNG=images?.properties?.length||0;
 for(let name of ['tick','advance','checkSave','revive','splash','drawArena','save','enter','poseFrame']){
  expect(fns.includes(name),'Missing required function '+name)
 }
 expect(report.inlinePNG>=5,'Missing image atlases');
 for(const o of images?.properties||[]){
  expect(o.value?.type==='StringLiteral'&&o.value.value.startsWith('data:image/png;base64,iVBORw0KGgo'),'Expected a PNG data URI')
 }
 const ids=[...skeleton.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
 expect(new Set(ids).size===ids.length,'Repeated static HTML element id');
 expect(['home','arena','panel','play'].every(k=>ids.includes(k)),'Missing primary game controls');
 expect(/<html\b[^>]*lang="vi"/i.test(skeleton),'Vietnamese page label missing');
 expect(skeleton.includes("connect-src 'none'")&&skeleton.includes("default-src 'none'"),'Missing offline CSP');
 expect(!/<(?:script|link|iframe|img|audio|video)\b[^>]*\b(?:src|href)=["'](?:https?:)?\/\//i.test(skeleton),'External resource in HTML');
 expect(!/\b(?:STYLE|PLAY)(?:15|17)\b/.test(skeleton),'Unresolved build marker');
} catch(error){report.errors.push(String(error.message).slice(0,260))}
report.passed=report.errors.length===0;
if(!report.passed){console.error(report.errors.join('\n'));process.exitCode=1}
console.log(JSON.stringify(report));
