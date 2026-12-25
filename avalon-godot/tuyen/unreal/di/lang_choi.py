"""The village can be played, inside Unreal, after dung_lang.py: what looks solid stops him, the people too, he begins on the road inside the west gate, and the game begins with Cai.   Run again when it says so."""
import os, sys, time, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT]; import dung_lang as L; from dung_lang import lib, actors, levels, say, M, U3
SOFT = ('tuft', 'leaves', 'falling', 'smoke', 'embers', 'shrub', 'cobble', 'mill_sails'); EXACT = ('ground', 'house', 'mill', 'forge', 'gate', 'stairs', 'well'); LEAF = ('leaf', 'straw', 'grass'); V = unreal.Vector
def solid():      # meshes: his body meets the very triangles one sees, but not the leaves
    ed = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); t = time.time(); left = 0
    for q in M['meshes']:
        n = q['name']
        if n.startswith(SOFT): continue
        o = next((a for a in (lib.load_asset(p) for p in lib.list_assets('/Game/Avalon/Lang/' + n, True)) if isinstance(a, unreal.StaticMesh)), None)
        if o is None: say('no mesh ' + n); continue
        b = o.get_editor_property('body_setup'); flag = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if b.get_editor_property('collision_trace_flag') == flag: continue
        if time.time() - t > 170: left += 1; continue
        slots = [str(s.get_editor_property('material_slot_name')).lower() for s in o.get_editor_property('static_materials')]
        for i in range(o.get_num_sections(0)):
            k = ed.get_lod_material_slot(o, 0, i)
            if any(x in slots[k] for x in LEAF) and not n.startswith('house'): ed.enable_section_collision(o, False, 0, i)
        if n.startswith(EXACT): s = o.get_editor_property('nanite_settings'); s.set_editor_property('fallback_target', unreal.NaniteFallbackTarget.PERCENT_TRIANGLES); s.set_editor_property('fallback_percent_triangles', 1.); o.set_editor_property('nanite_settings', s)
        b.set_editor_property('collision_trace_flag', flag); lib.save_loaded_asset(o, False)
    say('meshes made solid in %.0f s, %d left' % (time.time() - t, left)); return left
def floor(W, x, y): h = unreal.SystemLibrary.line_trace_single(W, V(x, y, 6000), V(x, y, -6000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); return h.to_tuple()[4] if h else None
def set_up():
    levels.load_level('/Game/Avalon/Oakheart'); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); [actors.destroy_actor(a) for a in actors.get_all_level_actors() if isinstance(a, unreal.PlayerStart) or a.get_actor_label().startswith('Bien_')]; sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; n = [0, 0, 0]; ground = None
    for a in actors.get_all_level_actors():
        name = a.get_actor_label()
        if isinstance(a, unreal.SkeletalMeshActor) and name.startswith('nguoi_'):
            if a.get_component_by_class(unreal.CapsuleComponent): continue
            h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.CapsuleComponent)); c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); c.set_capsule_size(30, 88, False); c.set_editor_property('relative_location', V(0, 0, 88)); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_profile_name('BlockAllDynamic'); n[2] += 1; continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            soft = name.startswith(SOFT); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION) if soft else c.set_collision_profile_name('BlockAll'); n[soft] += 1
            if name == 'ground': ground = a
    o, e = ground.get_actor_bounds(False); say('solid %d, soft %d, people %d; ground %.0f x %.0f m' % (*n, e.x / 50, e.y / 50)); cube = lib.load_asset('/Engine/BasicShapes/Cube')
    for i, (x, y) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):      # nobody falls off the edge of the land
        a = actors.spawn_actor_from_object(cube, V(o.x + x * (e.x - 300), o.y + y * (e.y - 300), o.z)); a.set_actor_label('Bien_%d' % i); a.set_actor_scale3d(V(1 if x else e.x / 50, 1 if y else e.y / 50, 80)); c = a.static_mesh_component; c.set_collision_profile_name('BlockAll'); c.set_visibility(False)
    g = M['gates'][0]; x, y = (g[0] - 12 * g[3]) * 100, (g[2] - 12 * g[5]) * 100; z = floor(W, x, y); say('he begins at %.0f %.0f, floor %s' % (x, y, z)); z = z.z if hasattr(z, 'z') else 0
    a = actors.spawn_actor_from_class(unreal.PlayerStart, V(x, y, z + 100)); a.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(V(-g[3], -g[5], 0)), False); W.get_world_settings().set_editor_property('default_game_mode', unreal.load_asset('/Game/Avalon/CaiMoi/Di/GM_Cai').generated_class()); levels.save_current_level(); say('DONE the village can be played')
if __name__ == '__main__':
    try: solid() or set_up()
    except Exception: say(traceback.format_exc())
    unreal.SystemLibrary.quit_editor()
