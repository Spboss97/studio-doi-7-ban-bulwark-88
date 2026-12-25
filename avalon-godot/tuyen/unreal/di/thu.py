"""Cai is played, inside Unreal: he stands, walks, runs and stops as if by the keys; are his steps even, do his feet stop or slide?   writes di/thu.txt and Anh/thu_*.png"""
import os, sys, time, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/cai-moi', ROOT]; import dung_cai as C; from dung_cai import L, actors, levels, say, TO, LINE
OUT = open(HERE + '/thu.txt', 'w', encoding='utf8'); w = lambda *a: (OUT.write(' '.join(str(x) for x in a) + '\n'), OUT.flush()); GS = unreal.GameplayStatics
PLAN = [('stand', 2., 0, 0), ('walk', 5., 1, 0), ('stop', 1.5, 0, 0), ('run', 4., 1, 1), ('stop2', 1.5, 0, 0)]; SHOTS = [('walk', 1, 0, 0), ('walk', 1, 0, 90), ('walk', 1, 0, -40), ('run', 1, 1, 0), ('run', 1, 1, 90), ('run', 1, 1, -40), ('run', 1, 1, 180), ('stand', 0, 0, 20)]
class Try:
    def __init__(s): s.t0 = time.time(); s.i = -1; s.rows = {}; s.go = unreal.Vector(0, 1, 0); s.sh = 0; s.mode = 'begin'; s.h = unreal.register_slate_post_tick_callback(s.safe); levels.editor_request_begin_play()
    def safe(s, dt):
        try: s.tick(dt)
        except Exception: w(traceback.format_exc()); s.end()
    def end(s): unreal.unregister_slate_post_tick_callback(s.h); w('END'); say('DONE tried'); levels.editor_request_end_play(); unreal.SystemLibrary.quit_editor()
    def tick(s, dt):
        W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); now = time.time()
        if now - s.t0 > 170: w('too long, in', s.mode); return s.end()
        p = GS.get_player_character(W, 0) if W else None
        if s.mode == 'begin':
            if p and now - s.t0 > 15: s.mode = 'measure'; s.i = 0; s.at = GS.get_time_seconds(W); w('he is', p.get_class().get_name(), 'at', p.get_actor_location(), 'motion', p.mesh.get_anim_instance()); s.last = None
            return
        g = GS.get_time_seconds(W); c = p.mesh
        if s.mode == 'measure':
            name, long, go, run = PLAN[s.i]; p.set_editor_property('Run', bool(run)); go and p.add_movement_input(s.go, 1., False)
            if g != s.last: f = [c.get_socket_location(b) for b in ('lFoot', 'rFoot', 'pelvis', 'head')]; q = p.get_actor_location(); s.rows.setdefault(name, []).append((g - s.at, q.y, *[v for a in f for v in (a.y, a.z)], p.get_velocity().length(), q.z)); s.last = g
            if g - s.at > long: s.i += 1; s.at = g
            if s.i == len(PLAN): s.mode = 'look'; s.t1 = g; report(s.rows)
            return
        if s.sh == len(SHOTS): return s.end()
        name, go, run, yaw = SHOTS[s.sh]; p.set_editor_property('Run', bool(run)); go and p.add_movement_input(s.go * (1 if s.sh % 2 else -1), 1., False); GS.get_player_controller(W, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=-8, yaw=(90 if s.sh % 2 else -90) + yaw)); file = '%s/thu_%d.png' % (L.OUT, s.sh)
        if s.mode == 'look' and g - s.t1 > 1.6 + .13 * s.sh: os.path.exists(file) and os.remove(file); unreal.SystemLibrary.execute_console_command(W, 'HighResShot 1920x1080 filename="%s"' % file); s.mode = 'wait'; s.t2 = time.time()
        elif s.mode == 'wait' and ((os.path.exists(file) and time.time() - s.t2 > 1) or time.time() - s.t2 > 15): w('picture', s.sh, name, os.path.exists(file)); s.sh += 1; s.t1 = g; s.mode = 'look'
def report(R):
    for name, r in R.items():
        T_ = r[-1][0] - r[0][0]; w('%s: %d frames in %.1f s, head %.0f..%.0f cm, feet from %.1f cm, speed %.0f..%.0f' % (name, len(r), T_, min(q[9] - q[11] for q in r) + 92, max(q[9] - q[11] for q in r) + 92, min(min(q[3], q[5]) - q[11] for q in r) + 92, min(q[10] for q in r), max(q[10] for q in r)))
        if name not in ('walk', 'run'): continue
        w('  from the key to 20 cm/s: %.0f ms, to a foot that moves: %.0f ms, to full speed: %.0f ms' % (next(q[0] for q in r if q[10] > 20) * 1000, next(b[0] for a, b in zip(r, r[1:]) if max(abs(b[2] - a[2]), abs(b[4] - a[4])) > .3) * 1000, next((q[0] for q in r if q[10] > max(x[10] for x in r) * .97), 9) * 1000))
        e = []
        for k, f in ((2, 'l'), (4, 'r')):
            y = [(q[0], q[k] - q[6]) for q in r]
            for i, (t, v) in enumerate(y):
                near = [b for a, b in y[max(0, i - 40):i + 41] if abs(a - t) < .2]
                if v == max(near) and .2 < t < r[-1][0] - .2 and v > 5: e.append((t, f))
        e.sort(); gap = [round((b[0] - a[0]) * 1000) for a, b in zip(e, e[1:])]; w('  steps %s, ms apart %s' % (''.join(f for _, f in e), gap)); full = [q for q in r if q[0] > .7]
        still = 0; t0 = None
        for a, b in zip(full, full[1:]):
            d = max(abs((b[k] - b[1]) - (a[k] - a[1])) / max(b[0] - a[0], 1e-4) for k in (2, 4))
            if d < 15: t0 = a[0] if t0 is None else t0; still = max(still, b[0] - t0)
            else: t0 = None
        slip = [abs(b[k] - a[k]) / max(b[0] - a[0], 1e-4) for a, b in zip(full, full[1:]) for k in (2, 4) if a[k + 1] < min(q[k + 1] for q in full) + 1.2]; slip.sort(); w('  both feet at rest for at most %.0f ms; a foot on the ground slides %.0f cm/s (middle), %.0f (worst tenth)' % (still * 1000, slip[len(slip) // 2], slip[len(slip) * 9 // 10]))
try:
    say('trying'); levels.load_level(TO + '/CaiMoi_San'); [actors.destroy_actor(a) for a in actors.get_all_level_actors() if isinstance(a, (unreal.SkeletalMeshActor, unreal.GroomActor))]; W0 = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); W0.get_world_settings().set_editor_property('default_game_mode', unreal.load_asset(TO + '/Di/GM_Cai').generated_class()); a = actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, -1500, 100)); T_ = Try()
except Exception: w(traceback.format_exc()); unreal.SystemLibrary.quit_editor()
