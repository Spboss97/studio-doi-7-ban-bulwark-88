"""What Unreal lets Python do with a blueprint (writes di/do_bp.txt); changes nothing"""
import os, unreal, traceback
f = open(os.path.dirname(os.path.abspath(__file__)) + '/do_bp.txt', 'w', encoding='utf8'); w = lambda *a: (f.write(' '.join(str(x) for x in a) + '\n'), f.flush())
try:
    for n in ('BlueprintGraphEditor', 'BlueprintEditorLibrary', 'SubobjectDataSubsystem', 'SubobjectDataBlueprintFunctionLibrary', 'AddNewSubobjectParams', 'LevelEditorSubsystem'):
        c = getattr(unreal, n, None); w('=====', n)
        for k in dir(c) if c else []:
            if not k.startswith('_') and k not in dir(unreal.Object): w(k, '|', str(getattr(c, k).__doc__).replace('\n', ' ')[:330])
    bp = unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); d = unreal.get_default_object(bp.generated_class())
    w('mesh', d.mesh, d.mesh.get_editor_property('relative_location'), d.mesh.get_editor_property('relative_rotation'), 'capsule', d.capsule_component.get_unscaled_capsule_half_height(), 'speed', d.character_movement.max_walk_speed, d.character_movement.max_acceleration, d.character_movement.braking_deceleration_walking)
    s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L_ = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in s.k2_gather_subobject_data_for_blueprint(bp): q = L_.get_data(h); w('part', L_.get_variable_name(q), L_.get_object(q))
    G = unreal.BlueprintGraphEditor
    for g in unreal.BlueprintEditorLibrary.list_graphs(bp) if hasattr(unreal.BlueprintEditorLibrary, 'list_graphs') else []:
        e = G.get_graph_editor(g); w('graph', g.get_name(), e)
        for n in e.list_all_nodes(): w('  node', n.get_name(), n.get_class().get_name())
    gm = unreal.get_default_object(unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode').generated_class()); w('mode', gm.get_editor_property('default_pawn_class'), gm.get_editor_property('player_controller_class'))
    im = unreal.load_asset('/Game/Input/IMC_Default'); w('imc', [k for k in dir(im) if 'map' in k])
except Exception: w(traceback.format_exc())
w('END'); f.close(); unreal.SystemLibrary.quit_editor()
