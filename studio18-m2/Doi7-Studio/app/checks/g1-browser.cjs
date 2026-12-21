// C4: Node port of g1-browser.py for machines with Node + Playwright only. Usage: node checks/g1-browser.cjs <Avalon-17.html> [screenshot-prefix]
// Node port of checks/g1-browser.py (same selectors and thresholds)
const {chromium}=require('playwright');const path=require('path');const url=require('url');
(async()=>{const file=process.argv[2];const report=[];const browser=await chromium.launch();
for(const [w,h] of [[844,390],[960,520]])for(const lang of ['vi','en']){
 const page=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});const errors=[];page.on('pageerror',e=>errors.push(String(e)));let r;
 try{await page.goto(url.pathToFileURL(path.resolve(file)).href,{waitUntil:'load'});await page.waitForFunction(()=>typeof story!=='undefined'&&story&&story.length>0,null,{timeout:15000});
  await page.evaluate(l=>{gameStart(fresh());closePanel();locale17(l);},lang);await page.waitForTimeout(180);
  const sizes=await page.evaluate(()=>Array.from(document.querySelectorAll('#hud .brow,#hud .labels,#hud .count small,.controls small,.call,.stage span')).filter(x=>x.getBoundingClientRect().width&&x.textContent.trim()).map(x=>({text:x.textContent,size:parseFloat(getComputedStyle(x).fontSize),overflow:x.scrollWidth>x.clientWidth+2&&x.clientWidth>0})));
  if(process.argv[3])await page.screenshot({path:`${process.argv[3]}-${w}x${h}-${lang}.png`});
  await page.evaluate(()=>{closePanel();document.querySelector('[data-a=bag]').click()});await page.waitForTimeout(50);
  const gear=await page.evaluate(()=>Array.from(document.querySelectorAll('.armory .brow,.relic .brow,.gear-detail .brow')).filter(x=>x.getBoundingClientRect().width&&x.textContent.trim()).map(x=>({text:x.textContent,size:parseFloat(getComputedStyle(x).fontSize)})));
  await page.evaluate(()=>{splash();document.querySelector('[data-a=studio]').click()});await page.waitForTimeout(100);
  const boxes=await page.evaluate(()=>Array.from(document.querySelectorAll('dialog.wide:has(#demo) .reel button')).filter(x=>x.getBoundingClientRect().width).map(x=>x.getBoundingClientRect().height));
  r={viewport:`${w}x${h}`,lang,sizes,gear,reelMin:boxes.length?Math.min(...boxes):null,errors};
  r.pass=!!sizes.length&&!!boxes.length&&sizes.every(x=>x.size>=11.5&&!x.overflow)&&gear.every(x=>x.size>=11.5)&&Math.min(...boxes)>=28&&!errors.length;
 }catch(e){r={viewport:`${w}x${h}`,lang,pass:false,error:String(e),errors}}
 report.push(r);await page.close();}
await browser.close();console.log(JSON.stringify({reports:report,passed:report.filter(x=>x.pass).length,total:report.length},null,1));process.exit(report.every(x=>x.pass)?0:1)})();
