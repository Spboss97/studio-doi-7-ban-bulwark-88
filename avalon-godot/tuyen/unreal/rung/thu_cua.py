"""Plays the map for a few seconds and opens every door of the village: Interact on each, then how far its leaf has turned, then shut again. begin(say) -> lines in lenh/thu_cua.txt. Inside Unreal (a job of nghe.py; the play runs on after the job has ended)."""
import math, os, time, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); LV = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
class Run:
    def __init__(s): s.f = open(HERE + '/lenh/thu_cua.txt', 'w'); s.step = 0; s.t = time.time(); LV.editor_request_begin_play(); s.h = unreal.register_slate_post_tick_callback(s.tick)
    def say(s, *a): s.f.write(' '.join(map(str, a)) + '\n'); s.f.flush()
    def yaw(s): return [e.get_editor_property('relative_rotation').yaw for e in s.leaf]
    def end(s): unreal.unregister_slate_post_tick_callback(s.h); LV.editor_request_end_play(); s.say('END'); s.f.close()
    def tick(s, dt):
        try:
            w = ED.get_game_world(); d = time.time() - s.t
            if not w:
                if d > 90: s.say('no play'); s.end()
                return
            if s.step == 0:
                if d < 8: return
                s.a = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name().startswith('BP_Cua')]; s.leaf = [next(c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Leaf') for a in s.a]; s.y0 = s.yaw(); s.n = 0; s.step = 1; s.t = time.time(); [a.call_method('Interact') for a in s.a]
            elif s.step == 1:
                s.n += 1
                if d < 3.5: return
                y = s.yaw(); g = [round(b - a) for a, b in zip(s.y0, y)]; s.say('doors', len(g), 'opened by degrees', {k: g.count(k) for k in sorted(set(g))}, 'frames a second %.0f' % (s.n / d)); s.step = 2; s.t = time.time(); [a.call_method('Interact') for a in s.a]
            elif d > 3.5: g = [round(b - a) for a, b in zip(s.y0, s.yaw())]; s.say('shut again, off by', {k: g.count(k) for k in sorted(set(g))}); s.end()
        except Exception as e: s.say('ERROR', repr(e)); s.end()
def begin(say): global RUN; RUN = Run(); say('playing')
