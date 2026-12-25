"""Is the palisade shut? Fills the village from its middle: with the gates barred nobody may get out, with them open he must get out by every one. python kin.py OUT_DIR"""
import json, sys
import numpy as np
d = sys.argv[1]; J = json.load(open(d + '/oak.json')); H, B = J['high'], J['wall']; b = open(d + '/dat.bin', 'rb').read(); o = H['nx'] * H['nz'] * 4; W = np.frombuffer(b, 'u1', B['nx'] * B['nz'], o).reshape(B['nx'], B['nz']) > 0
def fill(shut, a):
    s = np.zeros_like(shut); s[a] = True
    while True:      # whole rows and columns at once
        n = s.sum()
        for ax in (0, 1):
            for back in (0, 1): 
                t, w = (np.moveaxis(s, ax, 0), np.moveaxis(shut, ax, 0)); r = range(1, len(t)) if not back else range(len(t) - 2, -1, -1)
                for i in r: t[i] |= t[i - 1 if not back else i + 1] & ~w[i]
        if s.sum() == n: return s
at = lambda x, z: (int((x - B['x0']) / B['cell']), int((z - B['z0']) / B['cell'])); mid = next(at(8 + k * .1, -4) for k in range(99) if not W[at(8 + k * .1, -4)]); X, Z = np.meshgrid(B['x0'] + np.arange(B['nx']) * B['cell'], B['z0'] + np.arange(B['nz']) * B['cell'], indexing='ij')
bar = W.copy()
for g in J['gates']: e = (X - g[0]) * g[3] + (Z - g[2]) * g[5]; k = abs((Z - g[2]) * g[3] - (X - g[0]) * g[5]); bar |= (abs(e) < .3) & (k < g[6] + .4)
a, c = fill(W, mid), fill(bar, mid); out = [at(g[0] + g[3] * 4, g[2] + g[5] * 4) for g in J['gates']]
print('gates open to the way:', [bool(a[q] and not c[q]) for q in out], '| with the gates barred he reaches', round(c.sum() * .01), 'm2, open', round(a.sum() * .01), 'm2'); sys.exit(0 if all(a[q] and not c[q] for q in out) else 1)
