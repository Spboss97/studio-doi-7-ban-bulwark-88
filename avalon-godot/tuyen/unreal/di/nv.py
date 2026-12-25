"""Cai to be played, inside Unreal: BP_Cai (Unreal's own third-person hero with Cai's body, his clothes and hair on the same bones; walks, with Shift he runs) and GM_Cai (the game that begins with him)"""
import os, sys, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/cai-moi', ROOT]; import dung_cai as C; from dung_cai import lib, actors, levels, say, TO, PARTS, GEAR, HIDES
AT = TO + '/Di'; T = '/Game/ThirdPerson/Blueprints/'; E = unreal.BlueprintEditorLibrary; SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary; WALK, RUN = 300., 600.
def pin(n, k, out=False): p = E.find_output_pin(n, k) if out else E.find_input_pin(n, k); assert p, '%s has no pin %s' % (n.get_name(), k); return p
def join(a, b): assert a.try_create_connection(b), 'cannot join'
def build():
    G_ = AT + '/GM_Cai'
    if lib.does_asset_exist(G_): g0 = lib.load_asset(G_); unreal.get_default_object(g0.generated_class()).set_editor_property('default_pawn_class', unreal.load_asset(T + 'BP_ThirdPersonCharacter').generated_class()); E.compile_blueprint(g0); lib.save_loaded_asset(g0, False)      # the game lets go of the old one first
    if lib.does_asset_exist(AT + '/BP_Cai'): say('old one away: %s' % lib.delete_asset(AT + '/BP_Cai')); unreal.SystemLibrary.collect_garbage()
    bp = lib.duplicate_asset(T + 'BP_ThirdPersonCharacter', AT + '/BP_Cai'); d = unreal.get_default_object(bp.generated_class()); body = C.one('Than/body', unreal.SkeletalMesh)
    for k, v in dict(skeletal_mesh_asset=body, anim_class=lib.load_asset(AT + '/Dong_tac/Cai_ABP_Unarmed').generated_class(), relative_location=unreal.Vector(0, 0, -91), bounds_scale=1.5, forced_lod_model=1).items(): d.mesh.set_editor_property(k, v)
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
    E.compile_blueprint(bp); get = unreal.BlueprintGraphEditor.get_graph_editor
    # when he is made: every piece follows his bones, the hair sits on his head
    G = get(E.find_graph(bp, 'UserConstructionScript')); last = E.find_then_pin(next(n for n in G.list_all_nodes() if isinstance(n, unreal.K2Node_FunctionEntry))); mesh = pin(G.add_get_member_variable_node('Mesh'), 'Mesh', True)
    for n in PARTS[1:]: f = G.add_call_function_node('/Script/Engine.SkinnedMeshComponent:SetLeaderPoseComponent'); join(pin(G.add_get_member_variable_node(n), n, True), E.find_self_pin(f)); join(mesh, pin(f, 'NewLeaderBoneComponent')); join(last, E.find_execute_pin(f)); last = E.find_then_pin(f)
    for n in ('toc', 'may', 'mi'):
        f = G.add_call_function_node('/Script/Engine.SceneComponent:K2_AttachToComponent'); join(pin(G.add_get_member_variable_node(n), n, True), E.find_self_pin(f)); join(mesh, pin(f, 'Parent')); pin(f, 'SocketName').set_pin_value('head'); [pin(f, k).set_pin_value('KeepRelative') for k in ('LocationRule', 'RotationRule', 'ScaleRule')]; join(last, E.find_execute_pin(f)); last = E.find_then_pin(f)
    # Shift (or the variable Run, for tests): he runs
    G = get(E.find_event_graph(bp)); G.add_member_variable('Run', E.get_basic_type_by_name('bool'), 'false'); E.set_blueprint_variable_instance_editable(bp, 'Run', True); E.compile_blueprint(bp); t = E.add_event_override(bp, 'ReceiveTick', unreal.IntPoint(-400, 1600)); F = G.add_call_function_node; pc = F('/Script/Engine.Pawn:GetController'); ca = F('/Script/Engine.GameplayStatics:GetPlayerController'); key = F('/Script/Engine.PlayerController:IsInputKeyDown'); either = F('/Script/Engine.KismetMathLibrary:BooleanOR'); pick = F('/Script/Engine.KismetMathLibrary:SelectFloat'); G.remove_nodes([pc])
    join(pin(ca, 'ReturnValue', True), E.find_self_pin(key)); pin(key, 'Key').set_pin_value('LeftShift'); join(pin(key, 'ReturnValue', True), pin(either, 'A')); join(pin(G.add_get_member_variable_node('Run'), 'Run', True), pin(either, 'B')); join(pin(either, 'ReturnValue', True), pin(pick, 'bPickA')); pin(pick, 'A').set_pin_value(str(RUN)); pin(pick, 'B').set_pin_value(str(WALK))
    s = G.add_set_member_variable_node('MaxWalkSpeed', '/Script/Engine.CharacterMovementComponent'); join(pin(G.add_get_member_variable_node('CharacterMovement'), 'CharacterMovement', True), E.find_self_pin(s)); join(pin(pick, 'ReturnValue', True), pin(s, 'MaxWalkSpeed')); old = E.find_then_pin(t); join(old, E.find_execute_pin(s))
    ok = E.compile_blueprint(bp); bad = [n.get_name() for g in E.list_graphs(bp) for n in get(g).list_nodes_with_errors()]; lib.save_loaded_asset(bp, False); say('BP_Cai compiled %s, faults %s' % (ok, bad))
    gm = lib.load_asset(G_) if lib.does_asset_exist(G_) else lib.duplicate_asset(T + 'BP_ThirdPersonGameMode', G_); unreal.get_default_object(gm.generated_class()).set_editor_property('default_pawn_class', bp.generated_class()); E.compile_blueprint(gm); lib.save_loaded_asset(gm, False); say('GM_Cai begins with %s' % unreal.get_default_object(gm.generated_class()).get_editor_property('default_pawn_class').get_name())
if __name__ == '__main__':
    try: build(); say('DONE he can be played')
    except Exception:
        say(traceback.format_exc())
        try: say([k for k in dir(E) if 'type' in k or 'list' in k]); say([k for k in dir(SL) if not k.startswith('_')][:60])
        except Exception: pass
    unreal.SystemLibrary.quit_editor()
