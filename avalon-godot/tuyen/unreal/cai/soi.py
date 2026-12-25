"""Cai anew, step 5b: the strands of toc.npz as toc.abc and may.abc for Unreal's groom.   python soi.py WORK_DIR OUT_DIR"""
import sys; from vai import *; bpy.ops.wm.read_factory_settings(use_empty=True); D, out = sys.argv[1:3]; hair = np.load(D + '/toc.npz')
# --- hair: Unreal wants x, y (turned), z up in cm; what Blender writes is (x, z, -y)
def hairs(P, R, f, wide):
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
    U = P * TALL * [100, -100, 100]; B = np.stack([U[..., 0], -U[..., 2], U[..., 1]], -1); c = bpy.data.hair_curves.new('h'); c.add_curves([P.shape[1]] * len(P)); c.set_types(type='POLY'); c.attributes['position'].data.foreach_set('vector', B.astype('f4').reshape(-1)); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', (R * wide / 2 * 100).astype('f4').reshape(-1)); o = bpy.data.objects.new('h', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.frame_start = bpy.context.scene.frame_end = 1; bpy.ops.wm.alembic_export(filepath=f, start=1, end=1, global_scale=1., export_hair=True, export_particles=False)
hairs(hair['P'], hair['R'], out + '/toc.abc', .00012); hairs(hair['B'], np.tile(np.linspace(1, .25, 6), (len(hair['B']), 1)), out + '/may.abc', .00017); hairs(hair['E'], np.tile(np.linspace(1, .2, 8), (len(hair['E']), 1)), out + '/mi.abc', .00010)
