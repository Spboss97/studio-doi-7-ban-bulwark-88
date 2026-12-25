"""Pictures out of the open editor: shoot([(name, eye, look at, field of view), ...], say) in centimetres of Unreal; they go to Anh/ and lenh/chup-xong.txt says when all are there. Frames a second come with them."""
import os, time, traceback
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/Anh'; os.makedirs(OUT, exist_ok=True)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
class Shots:
    def __init__(s, l, size=(1920, 1080), settle=8, done='chup-xong'):
        s.l = l; s.size = size; s.settle = settle; s.i = 0; s.log = []; s.done = HERE + '/lenh/%s.txt' % done; os.path.exists(s.done) and os.remove(s.done)
        s.cam = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector()); s.cam.set_actor_label('MayChup'); s.cam.camera_component.set_editor_property('constrain_aspect_ratio', False); s.go(); s.h = unreal.register_slate_post_tick_callback(s.tick)
    def go(s):
        n, eye, to, fov = s.l[s.i]; s.eye = eye; s.rot = unreal.MathLibrary.find_look_at_rotation(eye, to); s.cam.set_actor_location_and_rotation(eye, s.rot, False, False); s.cam.camera_component.set_field_of_view(fov)
        levels.editor_set_viewport_realtime(True); levels.editor_set_game_view(True); ed.set_level_viewport_camera_info(eye, s.rot); s.step = 'wait'; s.t = time.time(); s.beat = []; s.file = '%s/%s.png' % (OUT, n); os.path.exists(s.file) and os.remove(s.file)
    def tick(s, dt):
        try:
            now = time.time(); past = now - s.t; s.beat = (s.beat + [now])[-31:]
            if s.step == 'wait' and past > s.settle and (len(s.beat) == 31 and now - s.beat[0] < 4 or past > 150):
                s.fps = (len(s.beat) - 1) / (now - s.beat[0]); s.cam.set_actor_location_and_rotation(s.eye, s.rot, False, False); unreal.AutomationLibrary.take_high_res_screenshot(s.size[0], s.size[1], s.file, s.cam); s.step = 'shoot'; s.t = now
            elif s.step == 'shoot' and (os.path.exists(s.file) and past > 2 or past > 90):
                s.log.append('%s %s fps %.0f' % (s.l[s.i][0], os.path.exists(s.file), s.fps)); s.i += 1
                if s.i < len(s.l): s.go()
                else: s.end()
        except Exception: s.log.append(traceback.format_exc()); s.end()
    def end(s): unreal.unregister_slate_post_tick_callback(s.h); levels.eject_pilot_level_actor(); actors.destroy_actor(s.cam); open(s.done, 'w').write('\n'.join(s.log))
KEEP = []
def shoot(l, **k): KEEP.append(Shots(l, **k))
