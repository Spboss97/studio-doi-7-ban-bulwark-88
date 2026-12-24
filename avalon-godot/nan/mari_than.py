"""Thân Mari: tỉ lệ người thật cao 1,62 m (đo theo khuôn mẫu của chủ dự án): đầu 24 cm, eo thắt, hông nở, vai thon. Khớp xương giữ nguyên chỗ cũ nên mọi động tác vẫn khớp."""
from npc import *
HK = .98


class Mari(Human):
    def rows(s, grow=0.):
        k, up, g = s.k, s.up, grow      # áo lót và gi-lê dày thêm chừng 3 cm nên eo nặn hẹp hơn eo thật
        R = [(.83, .166, .112, -.008), (.90, .176, .120, -.014), (.96, .164, .112, -.010), (1.03, .126, .094, .000), (1.09, .108, .088, .004), (1.15, .110, .092, .005), (1.22, .127, .100, .004), (1.29, .144, .104, .001), (1.37, .152, .098, -.006), (1.43, .102, .074, -.014), (1.485, .056, .055, -.020)]; return [(up(y), x * k + g, z * k + g, c * k) for y, x, z, c in R]
