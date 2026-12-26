"""Cameras for the furnished houses: look(say, 'tavern', 'elder:in', ...) -> Anh/n_<name>_{out,in,back,up}.png. Inside Unreal."""
import importlib, json, math
import unreal, chup
from dung_rung import P, SRC
def views(name, q):
    x0, y0, z0, turn, k = q['at']; t = math.radians(turn); c, s = math.cos(t), math.sin(t); w = lambda x, y, z: P(x0 + (x * c - y * s) * k, y0 + (x * s + y * c) * k, z0 + z * k); h = next((d for d in q['dat'] if d[0] == 'hearth'), None); door = q['cua'][0] if q['cua'] else [0, -2.6, 0]; z = door[2]; o = {}
    a = max([abs(d[1]) for d in q['cua']] + [abs(h[1]) + .6 if h else 3.4]); f = door[1]; S = 1 if not h or h[1] > 0 else -1; hx = h[1] if h else S * a; b = -f
    if name.startswith('sap'): return dict(out=(w(-2.2, -3.2, 1.9), w(0, .2, 1.1), 62.), **{'in': (w(.9, -1.5, 1.75), w(-.4, .3, .95), 72.)})
    o['out'] = (w(-S * (a * .9 + 1.), f - 6.5, 3.0), w(0, 0, 2.5), 72.); o['in'] = (w(-S * (abs(hx) - 1.), f + .55, z + 1.72), w(hx, .5, z + .95), 88.); o['back'] = (w(hx - S * 1.35, b - .75, z + 1.72), w(-S * abs(hx) * .8, f + .3, z + .85), 88.); o['up'] = (w(-S * (abs(hx) - 1.2), f + .9, z + 4.25), w(hx * .8, .8, z + 3.3), 88.); o['door'] = (w(door[0] + .5, f - 2.6, 1.7), w(door[0] + .5, 0, 1.25), 70.); return o
def look(*names, size=(1280, 720), settle=6, done='chup-xong'):
    importlib.reload(chup); H = json.load(open(SRC + '/nha.json')); l = []
    for n in names: n, _, v = n.partition(':'); o = views(n, H[n]); l += [('n_%s_%s' % (n, e), *o[e]) for e in (v.split(',') if v else o) if e in o]
    chup.shoot(l, size=size, settle=settle, done=done)
