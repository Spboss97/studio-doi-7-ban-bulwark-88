import json,sys;d=json.load(open(sys.argv[1]));print(d['passed'],'/',d['total'])
for r in d['reports']:
  s=r.get('sizes',[]);g=r.get('gear',[])
  print(r['viewport'],r['lang'],r['pass'],'reelMin',r.get('reelMin'),'n',len(s),'minSize',min([x['size'] for x in s] or [0]),'gearN',len(g),'gearMin',min([x['size'] for x in g] or [0]),'small',[ (x['text'][:20],x['size']) for x in s+g if x['size']<11.5][:4],'overflow',[x['text'][:25] for x in s if x['overflow']][:4],'err',(r.get('errors') or [r.get('error')])[:2])
