"""Nặn lại riêng động tác của một người, bỏ bước tính bóng (nhanh): python3 chi_dong_tac.py MÔ_ĐUN NHÂN_VẬT THƯ_MỤC_RA
Rồi trong game: godot --headless --path . -s nan/thay_dong_tac.gd -- THƯ_MỤC_RA/NHÂN_VẬT.bin NHÂN_VẬT:ĐỘNG_TÁC,ĐỘNG_TÁC   (chỉ thay những động tác ấy, lưới giữ nguyên)"""
import importlib, os, sys
import numpy as np
import human
if __name__ == '__main__':
    mo, ten, ra = sys.argv[1:4]; human.shade = lambda p, *a, **k: np.ones(len(p.v)); cu = human.save; human.save = lambda path, *a, **k: cu(os.path.join(ra, os.path.basename(path)), *a, **k); getattr(importlib.import_module(mo), ten)()
