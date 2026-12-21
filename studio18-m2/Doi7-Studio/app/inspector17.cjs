'use strict';
// Test each staff submission in isolation, before it is admitted to the build.
// Pure numeric expressions only. No access to global objects or host bindings.
const vm=require('node:vm'), fs=require('node:fs');
const {id,js}=JSON.parse(fs.readFileSync(0,'utf8'));
const r={tested:0,failed:0,examples:[]};
try{
 const difficulty=id==='G03';
 const name=difficulty?'difficultyScale':'formationRole',arg=difficulty?'mode':'index';
 const head='function'+name+'('+arg+'){';
 if(!['G03','S03'].includes(id)||typeof js!=='string'||js.length>540||!js.replace(/\s/g,'').startsWith(head)||!js.trim().endsWith('}'))throw Error('Unexpected signature');
 const body=js.slice(js.indexOf('{')+1);
 if(/[^A-Za-z0-9{}\s;()?:.<>!=*/+%&|-]/.test(js)||/\/\/|\/\*|\*\/|\+\+|--|=>|(?<![!=<>])=(?!=)|\*\*|<!|<\//.test(js)||
    (body.match(/[A-Za-z][A-Za-z0-9]*/g)||[]).some(k=>!['if','else','return',arg,'null','Math','floor'].includes(k))||
    body.replace(/Math\.floor/g,'').includes('.'))throw Error('Use only simple arithmetic, comparisons, return, if, Math.floor and conditional operator');
 const ctx=vm.createContext(Object.create(null),{codeGeneration:{strings:false,wasm:false}});
 const vals=Array.from({length:difficulty?3:132},(_,i)=>i);
 ctx.input=vals.concat(vals.slice().reverse());
 const out=new vm.Script('"use strict";\n'+js+'\n;input.map(v=>'+name+'(v))').runInContext(ctx,{timeout:700});
 ctx.input.forEach((v,i)=>{
  const want=difficulty?[65,100,135][v]:Math.floor(v/12);
  r.tested++;if(out[i]!==want){r.failed++;if(r.examples.length<3)r.examples.push({v,want})}
 });
}catch(e){r.failed++;r.problem=String(e.message).slice(0,110)}
console.log(JSON.stringify(r));
