"""Tạo ORACLE.json: câu trả lời đúng cho map N để thử nhánh đạt của Studio 19."""
import json,sys
from pathlib import Path
s=json.load(open(sys.argv[1],encoding='utf8'));n=int(sys.argv[2]);m=s['maps'][n-1];M=m['monsters']
boss=m['boss'].split(',')[0].split(' trên ')[0].strip();nxt=m['next'] or 'Avalon'
o={'g02-reader_b':{f'm{i}':x['mechanic'][0] for i,x in enumerate(M[:5],1)},'s02-reader_b':{f'm{i}':x['mechanic'][0] for i,x in enumerate(M[5:],1)},
 'g01-reader_a':{f's{i}':x['status'][0] for i,x in enumerate(M[:5],1)},'s01-reader_a':{f's{i}':x['status'][0] for i,x in enumerate(M[5:],1)},
 'n11-av':{f'f{i}':x['fx'][0] for i,x in enumerate(M,1)},'g06-av':{f'p{i}':p for i,p in enumerate(m['props'][:6],1)},
 's06-av':{'weather':m['weather'][0],'critter':m['critters'][0]},
 'b12-av':{'ultimate':{1:'fire/torch',2:'nature/leaf-storm',3:'nature/poison-cloud',4:'nature/quake',5:'shadow/hex-sigil',6:'water/wave-crash',7:'impacts/ground-slam',8:'ice/blizzard-vortex',9:'fire/fire-breath',10:'lightning/lightning-strike'}[n],'phases':'3' if n>=4 else '2','second':'50'},
 'g04-literature':{'l1':f'Cai, con đã về {m["name"]} rồi sao? Nơi này chỉ còn tro.','l2':f'Hãy cẩn thận với {boss}, hắn giữ quả chuông.','l3':f'Đi tiếp đến {nxt}, đừng quay đầu lại con nhé.'},
 's04-literature':{'v1':'Đêm qua lửa cháy suốt, tôi không ngủ được.','v2':'Chúng tôi mất hết nhà cửa và ruộng vườn.','v3':'Mong ngày mai tiếng chuông sẽ ngân đúng nhịp.'},
 'g05-screenwriter':{'legend':f'Người ta kể rằng {boss} từng là kẻ canh giữ một quả chuông cổ. Khi chuông bị đánh ngược, hắn quên mất tên mình và chỉ còn biết giết chóc. Nay chuông đã ngân đúng, con đường tới {nxt} lại mở ra dưới ánh trăng mờ.'},
 's05-screenwriter':{'q1':f'Nói chuyện với {m["lead"]}.','q2':'Mở rương, ghé chợ và gặp thợ rèn.','q3':'Hạ 30 quái để mở sân trùm.','q4':f'Đánh bại {boss}.'},
 'h10-av':{'chest':'chest','market':'coin','smith':'anvil'},
 'g03-gamedev':{'code':'function monsterHP(map){return Math.round(26*Math.pow(1.35,map-1))}'},
 's03-gamedev':{'code':'function bossHP(map){return Math.round(280*Math.pow(1.4,map-1))}'},
 'g07-qa':{'verdict':'pass'},'s07-qa':{'verdict':'pass'},'t08-qa':{'t1':'S04'},'m09-qa':{'t1':'lesson'}}
Path(sys.argv[3]).write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
