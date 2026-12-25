"""Cai walks, step 1, inside Unreal: the motions that come with Unreal (Mannequin: standing, walking, running, jumping) carried over to Cai's bones -> /Game/Avalon/CaiMoi/Di
UnrealEditor.exe AvalonThu.uproject -RenderOffscreen -unattended -ExecCmds="py E:/AI/Avalon-Unreal/di/chuyen.py"   notes in di/chuyen.txt"""
import unreal, os, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); F = open(HERE + '/chuyen.txt', 'w', encoding='utf-8'); lib = unreal.EditorAssetLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools()
def w(s): F.write(str(s) + '\n'); F.flush()
TO = '/Game/Avalon/CaiMoi/Di'; MAN = '/Game/Characters/Mannequins'; SIDE = unreal.RetargetSourceOrTarget; TALL = 1.84 / 1.80
CLIPS = dict(idle=('MM_Idle', 0., True), walk=('MF_Unarmed_Walk_Fwd', 3., True), jog=('MF_Unarmed_Jog_Fwd', 6., True), jump=('MM_Jump', 2., False), fall=('MM_Fall_Loop', 3., True), land=('MM_Land', 0., False))      # speed in metres a second
def first(folder, cls): return next(q for q in (lib.load_asset(p) for p in lib.list_assets(folder, True)) if isinstance(q, cls))
par_ = []
FINGERS = [(a + s, '%s%s1' % (l, g), '%s%s3' % (l, g)) for l, s in (('l', 'Left'), ('r', 'Right')) for a, g in (('Thumb', 'Thumb'), ('Index', 'Index'), ('Middle', 'Mid'), ('Ring', 'Ring'), ('Pinky', 'Pinky'))]
def chains(hip): return [('Spine', 'abdomen', 'chest'), ('Neck', 'neck', 'neck'), ('Head', 'head', 'head')] + [c for l, s in (('l', 'Left'), ('r', 'Right')) for c in (('%sClavicle' % s, l + 'Collar', l + 'Collar'), ('%sArm' % s, l + 'Shldr', l + 'Hand'), ('%sLeg' % s, l + 'Thigh', l + 'Foot'), ('%sToe' % s, l + 'Toe', l + 'Toe'))] + FINGERS
MANNY = dict(Spine=('spine_01', 'spine_05'), Neck=('neck_01', 'neck_02'), Head=('head', 'head'), **{s + k: (a + e, b + e) for s, e in (('Left', '_l'), ('Right', '_r')) for k, a, b in (('Clavicle', 'clavicle', 'clavicle'), ('Arm', 'upperarm', 'hand'), ('Leg', 'thigh', 'foot'), ('Toe', 'ball', 'ball'))}, **{a + s: ('%s_01%s' % (b, e), '%s_03%s' % (b, e)) for s, e in (('Left', '_l'), ('Right', '_r')) for a, b in (('Thumb', 'thumb'), ('Index', 'index'), ('Middle', 'middle'), ('Ring', 'ring'), ('Pinky', 'pinky'))})
def new(n, cls, fac):
    p = TO + '/' + n
    if lib.does_asset_exist(p): lib.delete_asset(p)
    return tools.create_asset(n, TO, cls, fac)
def beats(P, own):      # when each foot is farthest forward of the hips, in frames and between them
    N = len(P) - 1; e = []
    for foot in ('lFoot', 'rFoot'):
        y = []
        for F_ in P[:N]:
            M = None; i = own.index(foot); up = []
            while i >= 0 and own[i] != 'pelvis_01': up.append(i); i = par_[i]
            for i in reversed(up): t = unreal.Transform(unreal.Vector(*F_[i][:3]), unreal.Quat(*F_[i][3:]).rotator()); M = t if M is None else unreal.MathLibrary.compose_transforms(t, M)
            h = F_[own.index('pelvis_01')]; M = unreal.MathLibrary.compose_transforms(M, unreal.Transform(unreal.Vector(0, 0, 0), unreal.Quat(*h[3:]).rotator())); y.append(M.translation.y)
        for i in range(N):
            if y[i] == max(y[(i + j) % N] for j in range(-6, 7)): a, b, c = y[i - 1], y[i], y[(i + 1) % N]; e.append((i + (.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c else 0), foot[0]))
    return sorted(e)
def even(P, own):      # the walk made even: the time between one foot's step and the other's is the same all the way round
    N = len(P) - 1; e = beats(P, own); k = len(e); w('steps at %s' % [('%.2f' % a, b) for a, b in e]); want = [e[0][0] + i * N / k for i in range(k + 1)]; have = [a for a, _ in e] + [e[0][0] + N]; out = []
    if k != 4 or any(e[i][1] == e[i - 1][1] for i in range(k)): w('steps not understood, left alone'); return P
    for f in range(N):
        x = f if f >= want[0] else f + N; i = max(j for j in range(k) if want[j] <= x + 1e-6); s = have[i] + (x - want[i]) / (want[i + 1] - want[i]) * (have[i + 1] - have[i]); s %= N; a = int(s); u = s - a; A, B = P[a], P[a + 1]; G = []
        for p, q in zip(A, B):
            sg = -1 if sum(p[j] * q[j] for j in range(3, 7)) < 0 else 1; m = [p[j] + (q[j] - p[j]) * u for j in range(3)] + [p[j] + (sg * q[j] - p[j]) * u for j in range(3, 7)]; l = sum(v * v for v in m[3:]) ** .5; G.append(m[:3] + [v / l for v in m[3:]])
        r = own.index('root'); go = P[-1][r][1] - P[0][r][1]; G[r][1] = P[0][r][1] + go * f / N; out.append(G)
    last = [list(v) for v in out[0]]; last[own.index('root')][1] += go; out.append(last); w('evened: steps at %s' % [('%.2f' % a, b) for a, b in beats(out, own)]); return out
def lay(q, P, own, some):
    k = q.controller; k.open_bracket('even', False); ok = 0
    for n in some: i = own.index(n); ok += k.set_bone_track_keys(n, [unreal.Vector(*F_[i][:3]) for F_ in P], [unreal.Quat(*F_[i][3:]) for F_ in P], [unreal.Vector(1, 1, 1)] * len(P), False)
    k.close_bracket(False); lib.save_loaded_asset(q, False); w('walk laid anew: %d of %d bones' % (ok, len(some)))
def rig(n, mesh, root, ch):
    r = new(n, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()); c = unreal.IKRigController.get_controller(r); w('%s mesh %s root %s' % (n, c.set_skeletal_mesh(mesh), c.set_retarget_root(root)))
    for a, s, e in ch:
        g = c.add_retarget_chain(a, s, e, '')
        if str(g) != a: w('  chain %s became %s (%s..%s)' % (a, g, s, e))
    solver = c.add_solver('/Script/IKRig.IKRigFullBodyIKSolver'); c.set_start_bone(root, solver)      # the feet are put where the other's feet are
    for a, s, e in ch:
        if a.endswith(('Leg', 'Arm')): q = c.add_new_goal(a + 'Goal', e); c.connect_goal_to_solver(q, solver); c.set_retarget_chain_goal(a, q)
    return r
try:
    if lib.does_directory_exist(TO): w('old ones away: %s' % lib.delete_directory(TO)); unreal.SystemLibrary.collect_garbage()      # before anything holds them
    body = first('/Game/Avalon/CaiMoi/Than/body', unreal.SkeletalMesh); man = lib.load_asset(MAN + '/Meshes/SKM_Manny_Simple'); comp = unreal.SkeletalMeshComponent(); comp.set_skinned_asset_and_update(body); names = [str(comp.get_bone_name(i)) for i in range(comp.get_num_bones())]; w('%d bones: %s' % (len(names), names[:6] + names[-4:]))
    hip = 'pelvis_01'; w('above the trunk: %s, above the hips: %s' % (comp.get_parent_bone('abdomen_012') if 'abdomen_012' in names else [n for n in names if 'abdomen' in n], comp.get_parent_bone(hip)))
    a = rig('IK_Manny', man, 'pelvis', [(k, *v) for k, v in MANNY.items()]); b = rig('IK_Cai', body, hip, chains(hip))
    t = new('RTG_Cai', unreal.IKRetargeter, unreal.IKRetargetFactory()); c = unreal.IKRetargeterController.get_controller(t); c.set_ik_rig(SIDE.SOURCE, a); c.set_ik_rig(SIDE.TARGET, b); c.set_preview_mesh(SIDE.SOURCE, man); c.set_preview_mesh(SIDE.TARGET, body)
    if c.get_num_retarget_ops() == 0: c.add_default_ops()
    c.assign_ik_rig_to_all_ops(SIDE.SOURCE, a); c.assign_ik_rig_to_all_ops(SIDE.TARGET, b); c.auto_map_chains(unreal.AutoMapChainType.EXACT, True); limbs = [l + k for l in 'lr' for k in ('Shldr', 'ForeArm', 'Hand', 'Thigh', 'Shin')]; c.auto_align_bones(limbs, unreal.RetargetAutoAlignMethod.CHAIN_TO_CHAIN, SIDE.TARGET);      # not the back: both stand upright already, and turned to match he goes bent
    w('turned %s' % {b_: '%.0f' % (2 * __import__('math').degrees(__import__('math').acos(min(1, abs(c.get_rotation_offset_for_retarget_pose_bone(b_, SIDE.TARGET).w))))) for b_ in limbs + ['abdomen', 'chest', 'neck', 'head', 'lCollar']}); w('ops %s' % [str(c.get_op_name(i)) for i in range(c.get_num_retarget_ops())]); w('map %s' % {str(k): str(v) for k, v in c.get_chain_map().items()})
    try: r = c.validate_retargeter(); w('check: %s' % r); w('  %s' % [(p, str(r.get_editor_property(p))[:600]) for p in dir(r) if not p.startswith('_') and p in ('errors', 'warnings', 'messages', 'is_valid', 'issues')])
    except Exception as e: w('check: %s' % e)
    old = TO + '/Dong_tac'
    if lib.does_directory_exist(old): lib.delete_directory(old)
    got = unreal.IKRetargetBatchOperation.duplicate_and_retarget([lib.find_asset_data(MAN + '/Anims/Unarmed/ABP_Unarmed')], man, body, t, search='', replace='', prefix='Cai_', suffix='', target_path=old, include_referenced_assets=True)
    for q in got: w('  %s %s' % (q.get_editor_property('asset_class_path').get_editor_property('asset_name'), q.package_name))
    lib.save_directory(TO, False, True); ab = next((q for q in (g.get_asset() for g in got) if isinstance(q, unreal.AnimBlueprint)), None); w('blueprint %s bones of %s' % (ab, ab and ab.get_editor_property('target_skeleton'))); ab = ab or lib.load_asset(old + '/Cai_ABP_Unarmed'); w('compiled %s' % unreal.BlueprintEditorLibrary.compile_blueprint(ab))
    # his bones through each motion, for the cloak
    import json; own = [n for n in names]; rc = unreal.IKRigController.get_controller(b); flat = lambda t: [t.translation.x, t.translation.y, t.translation.z, t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w]; J = dict(names=own, parents=[own.index(str(comp.get_parent_bone(n))) if str(comp.get_parent_bone(n)) in own else -1 for n in own], ref=[flat(rc.get_ref_pose_transform_of_bone(n)) for n in own], tall=TALL, clips={}); par_[:] = J['parents']; some = [n for n in own if not n.startswith('cape_')]; one = [0, 0, 0, 0, 0, 0, 1]
    for c, (n, speed, rnd) in CLIPS.items():
        q = lib.load_asset('%s/Cai_%s' % (old, n)); N = unreal.AnimationLibrary.get_num_frames(q); P = []
        for f in range(N + 1): got_ = dict(zip(some, unreal.AnimationLibrary.get_bone_poses_for_frame(q, some, f, False, body))); P.append([flat(got_[n_]) if n_ in got_ else one for n_ in own])
        if c == 'walk': P = even(P, own); lay(q, P, own, some)
        J['clips'][c] = dict(pose=P, speed=speed, round=rnd); w('%s %d frames read' % (c, len(P)))
    json.dump(J, open(os.path.dirname(HERE) + '/cai-moi/lam/di.json', 'w'))
except Exception: w(traceback.format_exc())
w('END'); F.close(); unreal.SystemLibrary.quit_editor()
