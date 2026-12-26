"""Joins the moves solved in parts.  gop.py <out .npz> <parts...>"""
import sys, numpy as np
D = {}
for p in sys.argv[2:]: D.update(np.load(p))
np.savez_compressed(sys.argv[1], **D); print(len(D) // 2, "moves")
