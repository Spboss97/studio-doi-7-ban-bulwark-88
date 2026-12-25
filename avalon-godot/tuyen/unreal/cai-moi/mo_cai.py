"""Opens the yard where Cai stands and looks at him; changes nothing.   UnrealEditor.exe AvalonThu.uproject -ExecCmds="py E:/AI/Avalon-Unreal/cai-moi/mo_cai.py" """
import unreal
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); levels.load_level('/Game/Avalon/CaiMoi/CaiMoi_San'); eye, look = unreal.Vector(105, 340, 135), unreal.Vector(0, 0, 97)
n = [0]
def tick(dt):      # once the window stands
    n[0] += 1
    if n[0] == 30:
        unreal.unregister_slate_post_tick_callback(h); unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(eye, unreal.MathLibrary.find_look_at_rotation(eye, look)); levels.editor_set_game_view(True); levels.editor_set_viewport_realtime(True); unreal.log('AVALON Cai stands open')
h = unreal.register_slate_post_tick_callback(tick)
