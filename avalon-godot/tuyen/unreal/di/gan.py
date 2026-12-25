"""Cai walks, step 3, inside Unreal: the cloak's motion (lam/di_ao.json) laid into Cai's motions, and pictures of them beside Unreal's own man (Anh/di_*.png)   -DiChup: only the pictures"""
import os, sys, json, time, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/cai-moi', ROOT]; import dung_cai as C; from dung_cai import L, lib, actors, levels, say, LINE, TO, PARTS, GEAR
CLIPS = dict(idle='MM_Idle', walk='MF_Unarmed_Walk_Fwd', jog='MF_Unarmed_Jog_Fwd', jump='MM_Jump', fall='MM_Fall_Loop', land='MM_Land'); AT = TO + '/Di/Dong_tac/Cai_'
def cloak():
    J = json.load(open(ROOT + '/cai-moi/lam/di_ao.json'))
    for c, F in J['clips'].items():
        q = lib.load_asset(AT + CLIPS[c]); k = q.controller; n = unreal.AnimationLibrary.get_num_frames(q) + 1; k.open_bracket('cloak', False); ok = 0
        for b, name in enumerate(J['names']):
            k.add_bone_curve(name, False); K = [f[b] for f in F]; K = (K + [K[-1]] * n)[:n]; ok += k.set_bone_track_keys(name, [unreal.Vector(*v[:3]) for v in K], [unreal.Quat(*v[3:]) for v in K], [unreal.Vector(1, 1, 1)] * n, False)
        k.close_bracket(False); lib.save_loaded_asset(q, False); say('%s: %d of %d cloak bones move, %d frames' % (c, ok, len(J['names']), n))
def pictures():
    levels.load_level(TO + '/CaiMoi_San'); [actors.destroy_actor(a) for a in actors.get_all_level_actors() if isinstance(a, (unreal.SkeletalMeshActor, unreal.GroomActor, unreal.CameraActor))]; body = C.one('Than/body', unreal.SkeletalMesh); mesh = {n: C.one('Than/' + n, unreal.SkeletalMesh) for n in PARTS}; mats = {n: lib.load_asset(TO + '/Mat/C_' + n) for n in ('toc', 'may', 'mi')}; man = lib.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'); C.parts_ = lambda: {who: {p: a.skeletal_mesh_component for a in actors.get_all_level_actors() for p in PARTS if isinstance(a, unreal.SkeletalMeshActor) and a.get_actor_label() == (who if p == 'body' else who + '_' + p)} for who in WHO}; WHO.clear()
    for r, (c, ts) in enumerate((('idle', (0., .33, .66)), ('walk', (0., .25, .5)), ('jog', (0., .25, .5)), ('jump', (.3, .7, 1.)))):
        for i, t in enumerate(ts):
            at = unreal.Vector(i * 260 - 260, -900 * r, 0); q = lib.load_asset(AT + CLIPS[c]); who = '%s%d' % (c.capitalize(), i); WHO.append(who); C.stand(who, at, GEAR, body, q, mesh, mats); k = C.parts_()[who]['body']; k.set_play_rate(0.); k.set_position(t * q.get_play_length(), False)
            m = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, at + unreal.Vector(0, -170, 0)); m.set_actor_label('Manny'); mk = m.skeletal_mesh_component; mk.set_skinned_asset_and_update(man); o = lib.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/' + dict(idle='MM_Idle', walk='Walk/MF_Unarmed_Walk_Fwd', jog='Jog/MF_Unarmed_Jog_Fwd', jump='Jump/MM_Jump')[c]); mk.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); mk.override_animation_data(o, True, False, t * o.get_play_length(), 0.)
            for name, kk in (('Cai', k), ('Manny', mk)): mk.set_update_animation_in_editor(True); say('%s %.2f %s: %s' % (c, t, name, {b: '%.0f' % (kk.get_socket_location(b).z) for b in (('head', 'pelvis', 'lFoot', 'rFoot', 'chest') if name == 'Cai' else ('head', 'pelvis', 'foot_l', 'foot_r', 'spine_05'))}))
        for v, (e, l) in enumerate((((620, -120, 150), (0, -60, 95)), ((-60, -640, 170), (0, 0, 95)))): eye = unreal.Vector(e[0], e[1] - 900 * r, e[2]); a = actors.spawn_actor_from_class(unreal.CameraActor, eye); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(eye, unreal.Vector(l[0], l[1] - 900 * r, l[2])), False); a.set_actor_label('Canh_%d' % (r * 2 + v)); a.camera_component.set_field_of_view(62)
WHO = []
try:
    if '-DiChup' not in LINE: levels.load_level(TO + '/CaiMoi_San'); cloak()
    pictures(); shots = L.Shots('di')
except Exception: say(traceback.format_exc()); unreal.SystemLibrary.quit_editor()
