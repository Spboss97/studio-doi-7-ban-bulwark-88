from pathlib import Path
import re,json,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'src/style.css'
s=p.read_text()
checks={
 'narrow font override': bool(re.search(r'#hud \.brow,\.count small,\.controls small,\.call,\.stage span\{font-size:11\.5px!important\}',s)),
 'landscape row': bool(re.search(r'#play\{grid-template-rows:54px auto\}',s)),
 'landscape button min height': bool(re.search(r'dialog\.wide:has\(#demo\) \.reel button\{min-height:28px\}',s)),
 'gear label override': bool(re.search(r'\.gear-detail \.brow[^{}]*\{font-size:12px!important\}',s))
}
print(json.dumps(dict(checks=checks,passed=sum(checks.values()),total=len(checks),scope='static CSS only; not computed style or clipping'),indent=2))
sys.exit(0 if all(checks.values()) else 1)
