'use strict';
// Grades a GameDev balance function for Studio 19 in isolation.
// Only arithmetic, comparisons, return, if, Math.round/floor/pow and the conditional operator.
const vm=require('node:vm'),fs=require('node:fs');
const {name,arg,js,want}=JSON.parse(fs.readFileSync(0,'utf8'));
const r={tested:0,failed:0,examples:[],values:null};
try{
 const head='function'+name+'('+arg+'){';
 if(typeof js!=='string'||js.length>400||!js.replace(/\s/g,'').startsWith(head)||!js.trim().endsWith('}'))throw Error('Signature must be function '+name+'('+arg+'){...}');
 const body=js.slice(js.indexOf('{')+1);
 if(/[^A-Za-z0-9{}\s;()?:.,<>!=*/+%&|-]/.test(js)||/\/\/|\/\*|\+\+|--|=>|(?<![!=<>])=(?!=)|\*\*/.test(js)||
   (body.match(/[A-Za-z][A-Za-z0-9]*/g)||[]).some(k=>!['if','else','return',arg,'Math','round','floor','pow'].includes(k)))
  throw Error('Use only arithmetic, return, if, Math.round, Math.floor and Math.pow');
 const ctx=vm.createContext(Object.create(null),{codeGeneration:{strings:false,wasm:false}});
 ctx.Math=Object.freeze({round:Math.round,floor:Math.floor,pow:Math.pow});
 const out=new vm.Script('"use strict";\n'+js+'\n;[1,2,3,4,5,6,7,8,9,10].map(v=>'+name+'(v))').runInContext(ctx,{timeout:500});
 r.values=Array.from(out);
 want.forEach((w,i)=>{r.tested++;if(out[i]!==w){r.failed++;if(r.examples.length<3)r.examples.push({map:i+1,want:w,got:out[i]})}});
}catch(e){r.failed++;r.problem=String(e.message).slice(0,140)}
console.log(JSON.stringify(r));
