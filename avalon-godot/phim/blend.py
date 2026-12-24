"""Lâu đài của Vua Không Tên thành một tệp Blender, đủ lưới, màu, chất liệu, mặt trời và biển, để xem hoặc sửa tay.
godot --headless --path . -s phim/xuat.gd -- phim/so lau_dai && python phim/blend.py [chỗ-lưu]      python đã cài gói bpy; mặc định lưu blender/lau_dai.blend
Nhà vua có lệnh riêng: cd nan && python bosses.py trum_10 && python blend.py trum_10"""
import os, sys, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from kho import *
to = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'blender')); os.makedirs(to, exist_ok=True); sc = bpy.context.scene; sc.render.fps = 30
h = Data('lau_dai').h; got = castle(); d = np.array(h['sun'], float); d /= np.linalg.norm(d)
def mark(name, at): o = bpy.data.objects.new(name, None); o.empty_display_size = .6; o.location = P(at); sc.collection.objects.link(o)
mark('vua_ngoi_dat_goc_vua_o_day', (0, .80, -10.0)); mark('vua_danh', (0, .13, -3.5)); mark('giua_san', (0, .13, 2.5)); mark('elen_dung_keo_chuong', (7.6, 37.16, -21.9))
sun = bpy.data.lights.new('trang', 'SUN'); sun.energy = 1.2; sun.color = (.55, .55, 1.); o = bpy.data.objects.new('trang', sun); sc.collection.objects.link(o); o.rotation_euler = (-(P(1., 1.4, 1.2))).to_track_quat('-Z', 'Y').to_euler()
for i, (at, k, c) in enumerate((((0, 6, -11), 900, (1., .33, .14)), ((-11, 9, -7), 1200, (1., .48, .25)), ((11, 9, -7), 1200, (1., .48, .25)), ((0, 7, 4.5), 700, (.72, .70, 1.)), ((0, 26, -8), 3500, (1., .42, .2)))): lamp('POINT', at, c, k, .6, name='lua_%d' % i)
w = bpy.data.worlds.new('troi'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .035, .09, 1)
cam = bpy.data.cameras.new('may_quay'); cam.lens = 24; cam.clip_end = 1000; o = bpy.data.objects.new('may_quay', cam); sc.collection.objects.link(o); aim(o, (3, 2.2, 13), (0, 17, -18)); sc.camera = o
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(to, 'lau_dai.blend'), compress=True); print('đã lưu', os.path.join(to, 'lau_dai.blend'), sum(len(q.data.polygons) for q in got.values()), 'mặt')
