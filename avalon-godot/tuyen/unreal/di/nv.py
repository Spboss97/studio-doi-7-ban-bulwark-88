"""Cai to be played, inside Unreal: BP_Cai (Unreal's own third-person hero with Cai's body, his clothes and hair on the same bones; walks, with Shift he runs) and GM_Cai (the game that begins with him)"""
import os, sys, json, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/cai-moi', ROOT]; import dung_cai as C; from dung_cai import lib, actors, levels, say, TO, PARTS, GEAR, HIDES
AT = TO + '/Di'; T = '/Game/ThirdPerson/Blueprints/'; E = unreal.BlueprintEditorLibrary; SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary; WALK, RUN = 300., 600.
def pin(n, k, out=False): p = E.find_output_pin(n, k) if out else E.find_input_pin(n, k); assert p, '%s has no pin %s' % (n.get_name(), k); return p
def join(a, b): assert a.try_create_connection(b), 'cannot join'
import tran as TR; from tran import ITEMS
def stuffs():      # steel, shafts and gems; the leather and linen are those of his clothes
    P = unreal.MaterialProperty; out = {n: lib.load_asset(TO + '/Mat/C_' + n) for n in ('leather', 'linen')}
    for n, metal, tone, rough, body in (('steel', 1, 1.9, .30, 'float g = f.b(float3(W.xy * 1.7, W.z * .25)); return %s;'), ('haft', 0, 1.0, .58, 'float g = f.b(float3(W.xy * 2.6, W.z * .16)); return %s;'), ('gem', 0, 1.2, .15, 'float g = .5; return %s;')):
        m, X = C.new('C_' + n); vc = X(unreal.MaterialExpressionVertexColor, -900, -250); at = X(unreal.MaterialExpressionLocalPosition, -900, 100) if hasattr(unreal, 'MaterialExpressionLocalPosition') else X(unreal.MaterialExpressionTextureCoordinate, -900, 100); pre = '' if hasattr(unreal, 'MaterialExpressionLocalPosition') else 'float3 W = float3(P.x * 16, 0, P.y * 16); '; pre = pre or 'float3 W = P; '
        c = C.custom(m, C.NOISE + pre + body % ('pow(max(V.rgb, 0), 2.2) * %f * lerp(.62, 1.3, g)' % tone + (' * lerp(1, 1.35, V.a)' if n == 'steel' else '')), ['V', 'P'], 3, -500, 0); C.link(vc, '', c, 'V'); C.link(at, '', c, 'P'); C.mel.connect_material_property(c, '', P.MP_BASE_COLOR)
        r = C.custom(m, C.NOISE + pre + body % ('%f + .30 * (g - .45)' % rough), ['V', 'P'], 1, -500, 300); C.link(vc, '', r, 'V'); C.link(at, '', r, 'P'); C.mel.connect_material_property(r, '', P.MP_ROUGHNESS); C.number(X, metal, P.MP_METALLIC, 500)
        if n == 'gem': g = C.custom(m, 'return pow(max(V.rgb, 0), 2.2) * float3(1, .72, .35) * 3;', ['V'], 3, -500, 600); C.link(vc, '', g, 'V'); C.mel.connect_material_property(g, '', P.MP_EMISSIVE_COLOR)
        out[n] = C.done(m, n); lib.save_loaded_asset(m, False)
    m, X = C.new('C_string'); vc = X(unreal.MaterialExpressionVertexColor, -900, -250); at = X(unreal.MaterialExpressionLocalPosition, -900, 100); k = X(unreal.MaterialExpressionScalarParameter, -900, 300, parameter_name='Keo', default_value=0.); c = C.custom(m, 'return pow(max(V.rgb, 0), 2.2);', ['V'], 3, -500, 0); C.link(vc, '', c, 'V'); C.mel.connect_material_property(c, '', P.MP_BASE_COLOR); C.number(X, .7, P.MP_ROUGHNESS)      # the string goes back with the hand that draws it
    w = C.custom(m, 'return float3(0, -K * saturate(1 - abs(P.z) / 60), 0);', ['P', 'K'], 3, -500, 300); C.link(at, '', w, 'P'); C.link(k, '', w, 'K'); t = X(unreal.MaterialExpressionTransform, -250, 300, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); C.link(w, '', t, ''); C.mel.connect_material_property(t, '', P.MP_WORLD_POSITION_OFFSET); out['string'] = C.done(m, 'string'); lib.save_loaded_asset(m, False)
    return out
def weapons(body, part):      # the weapons of the game before (vu_khi.py), each on its bone where it rests, the staff in his hand -> [(piece, bone)]
    J = json.load(open(HERE + '/vu_khi.json')); files = sorted({m for m, _, _ in ITEMS.values()} | {'thuong'}); C.D.bring([(HERE + '/' + n + '.glb', AT + '/Vu_khi/' + n) for n in files]); S = stuffs(); a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector()); c = a.skeletal_mesh_component; c.set_skinned_asset_and_update(body); own = [str(c.get_bone_name(i)) for i in range(c.get_num_bones())]; out = []; mesh = {}
    for n in files: m = mesh[n] = C.one('Di/Vu_khi/' + n, unreal.StaticMesh); [m.set_material(i, S[str(q.material_slot_name).split('.')[0]]) for i, q in enumerate(m.static_materials)]; lib.save_loaded_asset(m, False)
    for n, (m, rest, on) in ITEMS.items():
        if rest is None: bone, rel = 'rHand', TR.in_hand('r')
        else:
            q = J[rest]; bone = q['bone'] + '_01' if q['bone'] + '_01' in own else q['bone']; assert bone in own, bone
            R = q['turn']; X, Z = (unreal.Vector(k * R[0][i], -k * R[1][i], k * R[2][i]) for i, k in ((0, 1), (2, 1))); w = unreal.Transform(unreal.Vector(100 * q['at'][0], -100 * q['at'][1], 100 * q['at'][2]), unreal.MathLibrary.make_rot_from_zx(Z, X)); rel = unreal.MathLibrary.make_relative_transform(w, c.get_socket_transform(bone, unreal.RelativeTransformSpace.RTS_COMPONENT)); TR.REST[n] = (bone, rel)
        o = part(unreal.StaticMeshComponent, n)
        for k, v in dict(static_mesh=mesh[m], relative_location=rel.translation, relative_rotation=rel.rotation.rotator(), visible=0 in on).items(): o.set_editor_property(k, v)
        o.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); out.append((n, bone))
    say('pieces %s' % out); actors.destroy_actor(a); TR.MESH = mesh; return out
def pieces(ns):      # -Mon=gear_strap,gear_chest: these things of his brought in again
    C.D.bring([(C.RA + '/' + n + '.glb', TO + '/Than/' + n) for n in ns]); mats = C.stuffs()
    for n in ns:
        b = C.one('Than/' + n, unreal.SkeletalMesh); new = []
        for s in list(b.get_editor_property('materials')): q = str(s.get_editor_property('material_slot_name')).lower(); t = next((x for x in sorted(mats, key=len, reverse=True) if x in q), None); assert t, q; s.set_editor_property('material_interface', mats[t]); new.append(s)
        b.set_editor_property('materials', new); lib.save_directory(TO + '/Than/' + n, False, True); say('%s in, %d slots' % (n, len(new)))
def build():
    g = next((a[5:] for a in C.LINE.split() if a.startswith('-Mon=')), None); g and pieces(g.split(','))
    G_ = AT + '/GM_Cai'
    if lib.does_asset_exist(G_): g0 = lib.load_asset(G_); unreal.get_default_object(g0.generated_class()).set_editor_property('default_pawn_class', unreal.load_asset(T + 'BP_ThirdPersonCharacter').generated_class()); E.compile_blueprint(g0); lib.save_loaded_asset(g0, False)      # the game lets go of the old one first
    for n in ('BP_Soi', 'BP_Ten'): lib.does_asset_exist(AT + '/' + n) and lib.delete_asset(AT + '/' + n)
    if lib.does_asset_exist(AT + '/BP_Cai'): say('old one away: %s' % lib.delete_asset(AT + '/BP_Cai')); unreal.SystemLibrary.collect_garbage()
    bp = lib.duplicate_asset(T + 'BP_ThirdPersonCharacter', AT + '/BP_Cai'); d = unreal.get_default_object(bp.generated_class()); body = C.one('Than/body', unreal.SkeletalMesh)
    for k, v in dict(skeletal_mesh_asset=body, anim_class=lib.load_asset(AT + '/Dong_tac/Cai_ABP_Danh').generated_class(), relative_location=unreal.Vector(0, 0, -91), bounds_scale=1.5, forced_lod_model=1).items(): d.mesh.set_editor_property(k, v)
    d.mesh.set_collision_response_to_channel(unreal.CollisionChannel.ECC_WORLD_DYNAMIC, unreal.CollisionResponseType.ECR_IGNORE)      # his own arrow does not catch on the arm that holds the bow
    d.capsule_component.set_editor_property('capsule_half_height', 92.); m = d.character_movement
    for k, v in dict(max_walk_speed=WALK, max_acceleration=1500., braking_deceleration_walking=1400.).items(): m.set_editor_property(k, v)
    hs = SO.k2_gather_subobject_data_for_blueprint(bp); byname = {str(SL.get_variable_name(SL.get_data(h))): h for h in hs}
    def part(cls, name):
        h, why = SO.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=byname['Mesh'], new_class=cls, blueprint_context=bp)); SO.rename_subobject(h, name); q = SL.get_data(h); o = SL.get_object_for_blueprint(q, bp) if hasattr(SL, 'get_object_for_blueprint') else SL.get_object(q); assert o, 'no part %s: %s' % (name, why); return o
    for n in PARTS[1:]:
        o = part(unreal.SkeletalMeshComponent, n); show = n in GEAR or not any(g in GEAR for g in HIDES.get(n, ()))
        for k, v in dict(skeletal_mesh_asset=C.one('Than/' + n, unreal.SkeletalMesh), bounds_scale=1.5, forced_lod_model=1, visible=show, hidden_in_game=not show).items(): o.set_editor_property(k, v)
        o.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    levels.load_level(TO + '/CaiMoi_San'); a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector()); c = a.skeletal_mesh_component; c.set_skinned_asset_and_update(body); head = c.get_socket_transform('head', unreal.RelativeTransformSpace.RTS_COMPONENT); actors.destroy_actor(a); rel = unreal.MathLibrary.make_relative_transform(unreal.Transform(), head); say('head at %s' % head.translation)
    for n in ('toc', 'may', 'mi'):
        g = next(q for q in (lib.load_asset(p) for p in lib.list_assets(TO + '/Toc', True)) if isinstance(q, unreal.GroomAsset) and n in q.get_name()); o = part(unreal.GroomComponent, n)
        for k, v in dict(groom_asset=g, relative_location=rel.translation, relative_rotation=rel.rotation.rotator(), cast_shadow=n != 'mi').items(): o.set_editor_property(k, v)
        o.set_editor_property('override_materials', [lib.load_asset(TO + '/Mat/C_' + n)])
    rest = weapons(body, part)
    E.compile_blueprint(bp); get = unreal.BlueprintGraphEditor.get_graph_editor
    # when he is made: every piece follows his bones, the hair sits on his head
    G = get(E.find_graph(bp, 'UserConstructionScript')); last = E.find_then_pin(next(n for n in G.list_all_nodes() if isinstance(n, unreal.K2Node_FunctionEntry))); mesh = pin(G.add_get_member_variable_node('Mesh'), 'Mesh', True)
    for n in PARTS[1:]: f = G.add_call_function_node('/Script/Engine.SkinnedMeshComponent:SetLeaderPoseComponent'); join(pin(G.add_get_member_variable_node(n), n, True), E.find_self_pin(f)); join(mesh, pin(f, 'NewLeaderBoneComponent')); join(last, E.find_execute_pin(f)); last = E.find_then_pin(f)
    for n, bone in [(n, 'head') for n in ('toc', 'may', 'mi')] + rest:
        f = G.add_call_function_node('/Script/Engine.SceneComponent:K2_AttachToComponent'); join(pin(G.add_get_member_variable_node(n), n, True), E.find_self_pin(f)); join(mesh, pin(f, 'Parent')); pin(f, 'SocketName').set_pin_value(bone); [pin(f, k).set_pin_value('KeepRelative') for k in ('LocationRule', 'RotationRule', 'ScaleRule')]; join(last, E.find_execute_pin(f)); last = E.find_then_pin(f)
    # Shift (or the variable Run, for tests): he runs
    G = get(E.find_event_graph(bp)); G.add_member_variable('Run', E.get_basic_type_by_name('bool'), 'false'); E.set_blueprint_variable_instance_editable(bp, 'Run', True); E.compile_blueprint(bp); t = E.add_event_override(bp, 'ReceiveTick', unreal.IntPoint(-400, 1600)); F = G.add_call_function_node; pc = F('/Script/Engine.Pawn:GetController'); ca = F('/Script/Engine.GameplayStatics:GetPlayerController'); key = F('/Script/Engine.PlayerController:IsInputKeyDown'); either = F('/Script/Engine.KismetMathLibrary:BooleanOR'); pick = F('/Script/Engine.KismetMathLibrary:SelectFloat'); G.remove_nodes([pc])
    join(pin(ca, 'ReturnValue', True), E.find_self_pin(key)); pin(key, 'Key').set_pin_value('LeftShift'); join(pin(key, 'ReturnValue', True), pin(either, 'A')); join(pin(G.add_get_member_variable_node('Run'), 'Run', True), pin(either, 'B')); join(pin(either, 'ReturnValue', True), pin(pick, 'bPickA')); pin(pick, 'A').set_pin_value(str(RUN)); pin(pick, 'B').set_pin_value(str(WALK))
    s = G.add_set_member_variable_node('MaxWalkSpeed', '/Script/Engine.CharacterMovementComponent'); join(pin(G.add_get_member_variable_node('CharacterMovement'), 'CharacterMovement', True), E.find_self_pin(s)); join(pin(pick, 'ReturnValue', True), pin(s, 'MaxWalkSpeed')); old = E.find_then_pin(t); join(old, E.find_execute_pin(s))
    say('the arrow: %s' % (TR.shaft(TR.MESH['mui_ten']),)); say('he fights: %s' % (TR.cai(bp, E.find_then_pin(s)),))
    ok = E.compile_blueprint(bp); bad = [n.get_name() for g in E.list_graphs(bp) for n in get(g).list_nodes_with_errors()]; lib.save_loaded_asset(bp, False); say('BP_Cai compiled %s, faults %s' % (ok, bad))
    gm = lib.load_asset(G_) if lib.does_asset_exist(G_) else lib.duplicate_asset(T + 'BP_ThirdPersonGameMode', G_); unreal.get_default_object(gm.generated_class()).set_editor_property('default_pawn_class', bp.generated_class()); E.compile_blueprint(gm); lib.save_loaded_asset(gm, False); say('GM_Cai begins with %s' % unreal.get_default_object(gm.generated_class()).get_editor_property('default_pawn_class').get_name()); say('the wolf: %s' % (TR.wolf(),)); yard()
def yard():      # the same yard with three wolves in it, far enough to walk up to
    to = TO + '/San_dau'
    if lib.does_asset_exist(to): lib.delete_asset(to)
    levels.new_level_from_template(to, TO + '/CaiMoi_San'); [actors.destroy_actor(a) for a in actors.get_all_level_actors() if isinstance(a, (unreal.SkeletalMeshActor, unreal.GroomActor, unreal.CameraActor, unreal.PlayerStart))]
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property('default_game_mode', unreal.load_asset(AT + '/GM_Cai').generated_class()); actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, -1500, 100), unreal.Rotator(roll=0, pitch=0, yaw=90)); cls = unreal.load_asset(AT + '/BP_Soi').generated_class()
    for i, (x, y) in enumerate(((0, 300), (-500, 1500), (600, 2100))): w = actors.spawn_actor_from_class(cls, unreal.Vector(x, y, 70), unreal.Rotator(roll=0, pitch=0, yaw=-90)); w.set_actor_label('Soi_%d' % i)
    say('yard with wolves saved: %s' % levels.save_current_level())
if __name__ == '__main__':
    try: build(); say('DONE he can be played')
    except Exception:
        say(traceback.format_exc())
        try: say([k for k in dir(E) if 'type' in k or 'list' in k]); say([k for k in dir(SL) if not k.startswith('_')][:60])
        except Exception: pass
    unreal.SystemLibrary.quit_editor()
