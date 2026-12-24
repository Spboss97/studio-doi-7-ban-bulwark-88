"""Lends one body's move to another with the same bones: GODOT=... python3 nan/muon_nga.py FROM TO MOVE      (the Rider's fall comes from his elite: his own left the horse squatting)"""
import os, sys, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import mem
src, to, c = sys.argv[1:4]; d = tempfile.mkdtemp(); run = lambda *a: print(subprocess.run([mem.GODOT, '--headless', '--path', os.path.dirname(HERE), '-s', 'nan/mem_ra.gd', '--', *a], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout[-200:])
run('ra', d, src, to); a, b = mem.Beast_(f'{d}/{src}.mem'), mem.Beast_(f'{d}/{to}.mem'); q = 'q_' if b.N[0] == 'q_root' else ''; hi = q + 'hips'; k = b.rest[b.i(hi)][1] / a.rest[a.i(hi)][1]
Ra, Ta = a.C[c]; K = len(Ra); R = np.repeat(b.C['idle'][0][:1], K, 0); T = np.repeat(b.C['idle'][1][:1], K, 0)
w = np.clip(np.arange(K) / 9, 0, 1)
for n in b.N:
    if n not in a.N: continue
    i, j = b.i(n), a.i(n); D = Ra[:, j] @ a.C['idle'][0][0, j].T @ b.C['idle'][0][0, i]; R[:, i] = Ra[:, j] if n.startswith('q_') or n in ('hips', 'spine', 'chest', 'neck', 'head') else D
    if n == hi: T[:, i] = b.off[i] + (Ta[:, j] - a.off[j]) * k
b.C[c] = [R, T]; b.h['clips'][c] = dict(b.h['clips'][c], secs=a.h['clips'][c]['secs'], marks=a.h['clips'][c]['marks'])
for i, n in enumerate(b.N):
    if n.endswith('_nua'): j = b.i(n[:-4]); R[:, i] = mem.halved(R[:, j]); T[:, i] = T[:, j]
mem.write(b, f'{d}/{to}.moi', []); run('vao', d, to)
