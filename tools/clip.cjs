const {chromium}=require('playwright');const url=require('url');
(async()=>{const b=await chromium.launch();
for(const [w,h] of [[844,390],[960,520],[740,360]]){const p=await b.newPage({viewport:{width:w,height:h}});
await p.goto(url.pathToFileURL(process.argv[2]).href,{waitUntil:'load'});await p.waitForFunction(()=>typeof story!=='undefined'&&story);
await p.evaluate(()=>{gameStart(fresh());closePanel()});await p.waitForTimeout(150);
const r=await p.evaluate(()=>({doc:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],btns:Array.from(document.querySelectorAll('.controls button')).map(x=>{const r=x.getBoundingClientRect();return [x.textContent.trim().slice(0,8),Math.round(r.top),Math.round(r.bottom)]})}));
console.log(w+'x'+h,JSON.stringify(r));await p.close()}
await b.close()})();
