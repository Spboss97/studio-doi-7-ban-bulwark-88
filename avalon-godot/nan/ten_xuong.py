"""Tên 159 xương: tên Rigify và tên trong game. Không cần gói nào ngoài Python, để blend.py cũng dùng được."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
RIG = json.load(open(os.path.join(HERE, 'rigify_human.json')))      # [tên, cha, đầu, đuôi] của metarig, hệ Blender
OLD = {'spine': 'hips', 'spine.001': 'spine', 'spine.003': 'chest', 'spine.004': 'neck', 'spine.006': 'head', 'jaw': 'jaw'}
for S_ in 'LR': OLD.update({a + '.' + S_: b + S_ for a, b in dict(shoulder='clavi', upper_arm='arm', forearm='fore', hand='hand', thigh='thigh', shin='shin', foot='foot', toe='toe', eye='eye').items()}); OLD.update({'thumb.01.' + S_: 'thumb' + S_, 'f_middle.01.' + S_: 'fing' + S_, 'f_middle.02.' + S_: 'fing2' + S_, 'lid.T.' + S_: 'lid' + S_})
game = lambda n: OLD.get(n, n.replace('.', '_'))                    # tên trong game
RIGIFY = {game(q[0]): q[0] for q in RIG}                            # và ngược lại
PARENT = {game(q[0]): game(q[1]) if q[1] else 'root' for q in RIG}; SEG = {game(q[0]): (q[2], q[3]) for q in RIG}
NEW = [game(q[0]) for q in RIG if q[0] not in OLD]
