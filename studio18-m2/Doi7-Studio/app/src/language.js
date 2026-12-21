// Dictionaries contain source text only. Translation never modifies game data or HTML.
let lang17='vi';
const phrases17=new Map(),heads17=new Map(),cache17=new Map();
function register17(dictionary){
 for(const [key,value] of Object.entries(dictionary)){
  if(!key||typeof value!=='string')continue;
  if(!phrases17.has(key)){
   if(!heads17.has(key[0]))heads17.set(key[0],[]);
   heads17.get(key[0]).push(key)
  }
  phrases17.set(key,value)
 }
 for(const list of heads17.values())list.sort((a,b)=>b.length-a.length);
 cache17.clear()
}
function tr(s){
 if(lang17!=='en'||typeof s!=='string'||!s)return s;
 if(phrases17.has(s))return phrases17.get(s);
 if(cache17.has(s))return cache17.get(s);
 let result='';
 for(let i=0;i<s.length;){
  const phrase=heads17.get(s[i])?.find(v=>s.startsWith(v,i));
  if(phrase){result+=phrases17.get(phrase);i+=phrase.length}
  else result+=s[i++]
 }
 if(cache17.size>1536)cache17.clear();
 cache17.set(s,result);return result
}

