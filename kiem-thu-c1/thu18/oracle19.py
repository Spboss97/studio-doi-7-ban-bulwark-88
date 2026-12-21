"""Tạo ORACLE.json: câu trả lời đúng cho map N để thử nhánh đạt của Studio 19 (bản tiếng Anh + bản dịch)."""
import json,sys
from pathlib import Path
app=Path(sys.argv[1]).resolve().parent.parent;sys.path[:0]=[str(app),str(app/'team10'),str(app/'team11')]
import staff19
s=staff19.spec();staff19.spec_cache.update(s);n=int(sys.argv[2]);m=s['maps'][n-1];M=m['monsters']
o={'g02-reader_b':{f'm{i}':x['mechanic'][0] for i,x in enumerate(M[:5],1)},'s02-reader_b':{f'm{i}':x['mechanic'][0] for i,x in enumerate(M[5:],1)},
 'g01-reader_a':{f's{i}':x['status'][0] for i,x in enumerate(M[:5],1)},'s01-reader_a':{f's{i}':x['status'][0] for i,x in enumerate(M[5:],1)},
 'n11-av':{f'f{i}':x['fx'][0] for i,x in enumerate(M,1)},'g06-av':{f'p{i}':p for i,p in enumerate(m['props'][:6],1)},
 's06-av':{'weather':m['weather'][0],'critter':m['critters'][0]},
 'b12-av':{'ultimate':{1:'fire/torch',2:'nature/leaf-storm',3:'nature/poison-cloud',4:'nature/quake',5:'shadow/hex-sigil',6:'water/wave-crash',7:'impacts/ground-slam',8:'ice/blizzard-vortex',9:'fire/fire-breath',10:'lightning/lightning-strike'}[n],'phases':'3' if n>=4 else '2','second':'50'},
 'h10-av':{'chest':'chest','market':'coin','smith':'anvil'},
 'g03-gamedev':{'code':'function monsterHP(map){return Math.round(26*Math.pow(1.35,map-1))}'},
 's03-gamedev':{'code':'function bossHP(map){return Math.round(280*Math.pow(1.4,map-1))}'},
 'g07-qa':{'verdict':'pass'},'s07-qa':{'verdict':'pass'},'t08-qa':{'t1':'N11'},'m09-qa':{'t1':'lesson'}}
g=staff19.glossary(m);sc=m['script'];tr={}
src=dict(zip(('l1','l2','l3'),sc['lead']));src.update(zip(('v1','v2','v3'),sc['folk']));src['legend']=sc['legend'];src.update(zip(('q1','q2','q3','q4'),sc['quests']))
src.update({'k%d'%i:x['skill'] for i,x in enumerate(M,1)})
fill=['Đêm buông xuống trên vùng đất cũ','tiếng gió lặng lẽ thổi qua những mái nhà','người dân vẫn chờ ngày bình yên','ánh lửa nhỏ còn cháy bên đường','con đường phía trước còn dài','những bước chân mệt mỏi vẫn đi tiếp']
import random
words='đêm gió mưa lửa tro rừng suối núi biển sông trăng sao chuông cổng làng chợ rèn rương thuyền bến tháp mộ hoa táo cỏ đá sắt đồng băng tuyết khói bóng hồn máu kiếm khiên giáo cung tên sói quạ rắn rồng'.split()
for i,(f,t) in enumerate(src.items()):
 r=random.Random(f);v=', '.join(staff19.needs(t,g))
 while len(v)<int(len(t)*.6)+2:v+=' '+r.choice(words)
 tr[f]=v[:int(len(t)*1.9)+28].rstrip(', ')+'.'
fit=staff19.layout_fit(m['scenery']+' '+m['name']+' '+' '.join(m['props']))
order=(fit+[x for x in staff19.LAYOUTS if x not in fit])[:4]
lay=[order[i%4] if i%2==0 else order[(i//2+1)%4] for i in range(8)]
for i in range(7):
 if lay[i]==lay[i+1]:lay[i+1]=next(x for x in staff19.LAYOUTS if x not in (lay[i],lay[i+2] if i+2<8 else None))
o['g06-av'].update({f's{b}':lay[b-2] for b in range(2,10)});o['g06-av'].update({f'd{b}':['sparse','normal','normal','normal','dense','normal','dense','dense'][b-2] for b in range(2,10)})
o['d13-translator']=tr
Path(sys.argv[3]).write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
