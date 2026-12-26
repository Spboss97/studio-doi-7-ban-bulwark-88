"""Small helpers of dung.py: compile the formulas (no word) or make the cloud for the shade (the folder of skins)."""
import sys, numpy as np, than
if len(sys.argv) > 1: import nuong; nuong.solid(sys.argv[1])
else:
    for p in than.PARTS: P = np.random.default_rng(1).uniform(p.lo, p.hi, (64, 3)); d = p.f(P, 1); p.f(P, 0); p.c(P, np.tile([0, 0, 1.], (64, 1)), np.zeros(64))
