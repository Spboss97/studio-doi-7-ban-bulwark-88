"""Opens the yard where Cai stands and looks at him; changes nothing.   UnrealEditor.exe AvalonThu.uproject -ExecCmds="py E:/AI/Avalon-Unreal/cai-moi/mo_cai.py" """
import unreal
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); levels.load_level('/Game/Avalon/CaiMoi/CaiMoi_San'); eye, look = unreal.Vector(75, 440, 130), unreal.Vector(75, 0, 92); r = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():      # every piece of clothing follows its wearer's bones
    who, _, n = a.get_actor_label().partition('_')
    if who in ('Cai', 'Dan') and isinstance(a, unreal.SkeletalMeshActor): r.setdefault(who, {})[n] = a.skeletal_mesh_component
for d in r.values(): [k.set_leader_pose_component(d[''], True) for n, k in d.items() if n]
n = [0]
def tick(dt):      # once the window stands
    n[0] += 1
    if n[0] == 30:
        unreal.unregister_slate_post_tick_callback(h); unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(eye, unreal.MathLibrary.find_look_at_rotation(eye, look)); levels.editor_set_game_view(True); levels.editor_set_viewport_realtime(True); unreal.log('AVALON Cai stands open')
h = unreal.register_slate_post_tick_callback(tick)
