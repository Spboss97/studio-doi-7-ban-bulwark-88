# ngam.py: heads of a job (before anh12.py or noi.py): eyes and targets given as height over the ground
import importlib, chup, unreal, json, math
from dung_rung import P as E
importlib.reload(chup)
import array
act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); M = json.load(open('E:/AI/Avalon-Rung/Nguon/rong.json')); F_ = array.array('f'); F_.frombytes(open('E:/AI/Avalon-Rung/Nguon/r_cao.f32', 'rb').read()); k_ = (M['n'] - 1) / (2 * M['half'])
def ground(x, y): r, c = (M['top'] - y) * k_, (x + M['half']) * k_; i, j = int(r), int(c); u, v = r - i, c - j; q = lambda i, j: F_[min(max(i, 0), M['ny'] - 1) * M['n'] + min(max(j, 0), M['n'] - 1)]; return (q(i, j) * (1 - v) + q(i, j + 1) * v) * (1 - u) + (q(i + 1, j) * (1 - v) + q(i + 1, j + 1) * v) * u
g = lambda x, y: max(ground(x, y), -5.)
def shot(l, settle=6): chup.shoot([(n, E(x, y, g(x, y) + u), E(X, Y, g(X, Y) + U), f) for n, x, y, u, X, Y, U, f in l], size=(1280, 720), settle=settle)
