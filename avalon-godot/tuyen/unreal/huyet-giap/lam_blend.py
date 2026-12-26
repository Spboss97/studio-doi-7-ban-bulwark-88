"""The new .glb as a .blend with bones in groups and textures packed.   lam_blend.py <folder with bpy> <.glb> <.blend>"""
import sys; sys.path.insert(0, sys.argv[1]); import bpy as b
glb, out = sys.argv[2:4]; b.ops.wm.read_factory_settings(use_empty=True); s = b.context.scene; s.render.fps = 30; b.ops.import_scene.gltf(filepath=glb, bone_heuristic='TEMPERANCE', import_pack_images=True, disable_bone_shape=True)
rig = next(o for o in b.data.objects if o.type == 'ARMATURE'); rig.name = 'HuyetGiap'; rig.data.display_type = 'STICK'; ad = rig.animation_data
for t in ad.nla_tracks: t.mute = True
act = next(a for a in b.data.actions if a.name.startswith('Idle')); ad.action = act
if len(act.slots): ad.action_slot = act.slots[0]
s.frame_start, s.frame_end = 0, 149
for a in b.data.actions: a.use_fake_user = True
def group(n): return 'Tail' if n.startswith('Tail') else 'WingSkin' if n.startswith('Mang') else 'Muscle' if n.startswith(('Quadriceps', 'Biceps', 'Deltoid', 'Gluteal', 'Forearm', 'Calf')) else 'Foot' if n.startswith(('Digit', 'FingerJoint', 'Toe', 'Talon', 'Claw', 'Palm', 'Heel')) else 'Wings' if n.startswith(('Wing', 'Finger', 'Phalanx', 'Hook', 'Tip')) else 'Face' if n.startswith(('Jaw', 'Nose', 'Muzzle', 'Chin', 'Nostril', 'Eye', 'Cheek', 'Head', 'Lid', 'UpperLip', 'LowerLip', 'LowerLid', 'Tongue', 'Throat', 'Brow')) else 'Limb' if n.endswith(('_L', '_R')) else 'Core'
C = {}
for x in rig.data.bones:
    k = group(x.name)
    if k not in C: C[k] = rig.data.collections.new(k)
    C[k].assign(x)
b.context.preferences.filepaths.save_version = 0; b.ops.wm.save_as_mainfile(filepath=out, compress=True); b.ops.wm.open_mainfile(filepath=out); print('reopened: moves', len(b.data.actions), 'bones', len(b.data.armatures[0].bones), 'groups', len(b.data.armatures[0].collections), 'pictures packed', sum(1 for i in b.data.images if i.packed_file))
