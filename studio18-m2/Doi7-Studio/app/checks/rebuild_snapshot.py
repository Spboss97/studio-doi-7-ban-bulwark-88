"""Reassemble source from shipped snapshot without implying a new model run."""
from pathlib import Path
import re,json,sys
B=Path(__file__).resolve().parents[1]
old=(B/'checks/base.cjs').read_text()
# Prefix contains pinned world and audited TEAM17 JS. Preserve exactly.
prefix=old.split('// Dictionaries contain source text only.',1)[0]
core=('language','G03','S03','base','engine','loot','skills','pose')
# The shipped source G03/S03 placeholders are comments; TEAM17 prefix has the verified functions.
raw=prefix+'\n'.join((B/'src'/f'{x}.js').read_text() for x in core)
symbols=set(re.findall(r'^(?:const|let|function|class) ([A-Za-z_$][A-Za-z_$0-9]*)',raw,re.M))
symbols.update(['H','clamp','dist','TAU','difficultyScale','formationRole','TEAM17'])
base=raw+'\nmodule.exports={'+','.join(sorted(symbols))+'};\n'
(B/'checks/base.cjs').write_text(base)
if len(sys.argv)>1:
    out=Path(sys.argv[1]);png='{}'
    if len(sys.argv)>2:
        original=Path(sys.argv[2]).read_text()
        # PNG object is JSON on one line, copy unchanged only into private QA HTML.
        png=original.split('const PNG=',1)[1].split(';\n',1)[0];json.loads(png)
    ui='\n'.join((B/'src'/f'{x}.js').read_text() for x in ('world_en','story','draw','rig','view','bag'))
    html=(B/'src/page.html').read_text().replace('STYLE15',(B/'src/style.css').read_text()+'\n'+(B/'src/bag.css').read_text()).replace('PLAY15',raw.replace('"use strict";','',1)+'\nconst PNG='+png+';\n'+ui)
    out.write_text(html)
