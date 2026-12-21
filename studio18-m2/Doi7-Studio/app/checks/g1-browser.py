"""Actual Chromium UI checks at two landscape viewports and both locales."""
import sys,json
from pathlib import Path
import os,shutil
# C4: use DOI7_CHROMIUM or a system Chromium when present, otherwise Playwright's own browser.
EXE=os.environ.get('DOI7_CHROMIUM') or next((x for x in ('/usr/bin/chromium','/usr/lib/chromium/chromium') if os.path.exists(x)),None)
from playwright.sync_api import sync_playwright
report=[]
with sync_playwright() as p:
 browser=p.chromium.launch(**({'executable_path':EXE} if EXE else {}),headless=True,args=['--no-sandbox'])
 for width,height in [(844,390),(960,520)]:
  for lang in ['vi','en']:
   page=browser.new_page(viewport=dict(width=width,height=height))
   errors=[]
   page.on('pageerror',lambda e: errors.append(str(e)))
   try:
    page.goto(Path(sys.argv[1]).resolve().as_uri(),wait_until='load')
    # C4: the world and story are set after sprites decode; wait instead of racing initialize().
    page.wait_for_function("()=>typeof story!=='undefined'&&story&&story.length>0",timeout=15000)
    page.evaluate('()=>{gameStart(fresh());closePanel();locale17('+json.dumps(lang)+');}')
    page.wait_for_timeout(180)
    sizes=page.evaluate('''()=>Array.from(document.querySelectorAll('#hud .brow,#hud .labels,#hud .count small,.controls small,.call,.stage span')).filter(x=>x.getBoundingClientRect().width&&x.textContent.trim()).map(x=>({text:x.textContent,size:parseFloat(getComputedStyle(x).fontSize),overflow:x.scrollWidth>x.clientWidth+2&&x.clientWidth>0}))''')
    page.evaluate("()=>{closePanel();document.querySelector('[data-a=bag]').click()}")
    page.wait_for_timeout(50)
    gear=page.evaluate('''()=>Array.from(document.querySelectorAll('.armory .brow,.relic .brow,.gear-detail .brow')).filter(x=>x.getBoundingClientRect().width&&x.textContent.trim()).map(x=>({text:x.textContent,size:parseFloat(getComputedStyle(x).fontSize)}))''')
    page.evaluate("()=>{splash();document.querySelector('[data-a=studio]').click()}")
    page.wait_for_timeout(100)
    boxes=page.evaluate('''()=>Array.from(document.querySelectorAll('dialog.wide:has(#demo) .reel button')).filter(x=>x.getBoundingClientRect().width).map(x=>x.getBoundingClientRect().height)''')
    result=dict(viewport=f'{width}x{height}',lang=lang,sizes=sizes,gear=gear,reelMin=min(boxes) if boxes else None,errors=errors)
    result['pass']=bool(sizes) and bool(boxes) and all(x['size']>=11.5 and not x['overflow'] for x in sizes) and all(x['size']>=11.5 for x in gear) and min(boxes)>=28 and not errors
   except Exception as e: result=dict(viewport=f'{width}x{height}',lang=lang,pass_=False,error=str(e),errors=errors);result['pass']=False
   report.append(result);page.close()
 browser.close()
print(json.dumps(dict(reports=report,passed=sum(x['pass'] for x in report),total=len(report)),ensure_ascii=False,indent=2))
sys.exit(0 if all(x['pass'] for x in report) else 1)
