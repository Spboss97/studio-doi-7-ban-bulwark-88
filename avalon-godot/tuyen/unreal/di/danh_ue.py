"""Cai fights, step 2, inside Unreal: the moves of danh.py as clips (Di/Don/K_SET_CLIP), his cloak in them, the walking blueprint given hands that hold; the wolf (Di/Soi)
-Lam=clips: only the clips   -Lam=khung: only the blueprint   -Lam=soi: only the wolf   -Bo=kiem,riu: only these sets"""
import os, sys, re, json, time, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/cai-moi', ROOT]; import dung_cai as C, so_do as Q; from dung_cai import L, lib, say, TO, LINE
AT = TO + '/Di'; WHAT = (re.findall(r'-Lam=(\w+)', LINE) or [''])[0]; ONLY = (re.findall(r'-Bo=([\w,]+)', LINE) or [','.join(Q.SETS)])[0].split(','); GAIT = ('walk', 'jog', 'jump', 'fall', 'land')
def clips():
    t0 = time.time(); J = json.load(open(ROOT + '/cai-moi/lam/di.json')); A = json.load(open(ROOT + '/cai-moi/lam/di_ao.json')); names = J['names']; body = [(i, n) for i, n in enumerate(names) if not n.startswith('cape_')]; one = unreal.Vector(1, 1, 1); say('read in %.0f s' % (time.time() - t0))
    for c, q in J['clips'].items():
        if c.split('_')[0] not in ONLY or '_' not in c or c.split('_')[1] in GAIT: continue
        p = AT + '/Don/K_' + c; P, F = q['pose'], A['clips'][c]; n = len(P); a = lib.load_asset(p) if lib.does_asset_exist(p) else lib.duplicate_asset(AT + '/Dong_tac/Cai_MM_Idle', p); k = a.controller; k.open_bracket('blow', False); k.set_number_of_frames(unreal.FrameNumber(n - 1), False); ok = 0
        for name, G in [(m, [f[i] for f in P]) for i, m in body] + [(m, [f[b] for f in F]) for b, m in enumerate(A['names'])]:
            G = (G + [G[-1]] * n)[:n]; ok += k.set_bone_track_keys(name, [unreal.Vector(*v[:3]) for v in G], [unreal.Quat(*v[3:]) for v in G], [one] * n, False) or (k.add_bone_curve(name, False) and k.set_bone_track_keys(name, [unreal.Vector(*v[:3]) for v in G], [unreal.Quat(*v[3:]) for v in G], [one] * n, False))
        k.close_bracket(False); lib.save_loaded_asset(a, False); say('K_%s: %d of %d bones, %d frames, %.2f s long' % (c, ok, len(body) + len(A['names']), n, a.get_play_length()))
    say('clips in %.0f s' % (time.time() - t0))
def frame():
    P = AT + '/Dong_tac/Cai_ABP_Danh'
    if lib.does_asset_exist(P): lib.delete_asset(P)
    ab = lib.duplicate_asset(AT + '/Dong_tac/Cai_ABP_Unarmed', P); say('hands that hold: %s' % (Q.stance(ab, [lib.load_asset(AT + '/Don/K_%s_idle' % s) for s in Q.SETS]),)); lib.save_loaded_asset(ab, False)
def wolf():
    import dung_lang as T; T.ROOT = AT + '/Soi'; C.D.bring([(HERE + '/tho/soi.glb', AT + '/Soi/Con')]); got = [lib.load_asset(p) for p in lib.list_assets(AT + '/Soi/Con', True)]; say('the wolf: %s' % [(type(q).__name__, q.get_name()) for q in got]); m = next(q for q in got if isinstance(q, unreal.SkeletalMesh)); S = {}
    ms = list(m.materials)
    for q in ms: n = str(q.material_slot_name).split('.')[0]; S[n] = S.get(n) or T.material(n); q.set_editor_property('material_interface', S[n])
    m.set_editor_property('materials', ms); [lib.save_loaded_asset(q, False) for q in list(S.values()) + got]; b = m.get_bounds(); say('its stuffs %s, half its size %s at %s' % (list(S), b.box_extent, b.origin)); say('moves %s' % [(q.get_name(), round(q.get_play_length(), 2)) for q in got if isinstance(q, unreal.AnimSequence)])
try:
    if WHAT in ('', 'clips'): clips()
    if WHAT in ('', 'khung'): frame()
    if WHAT in ('', 'soi'): wolf()
    say('DONE fight, step 2')
except Exception: say(traceback.format_exc())
unreal.SystemLibrary.quit_editor()
