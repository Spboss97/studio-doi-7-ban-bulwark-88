"""Cai is tried in the fight, inside Unreal: each set by itself against one wolf. He runs up with the weapon on him, draws when the wolf is near, strikes till it is dead, runs on and puts the weapon away.   -Bo=kiem,riu: only these   writes di/thu_dau.txt and Anh/dau_SET_*.png"""
import os, re, sys, time, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/cai-moi', ROOT]; import dung_cai as C, so_do as Q; from dung_cai import L, actors, levels, say, TO, LINE
OUT = open(HERE + '/thu_dau.txt', 'w', encoding='utf8'); w = lambda *a: (OUT.write(' '.join(str(x) for x in a) + '\n'), OUT.flush()); GS = unreal.GameplayStatics; WHO = (re.findall(r'-Bo=([\w,]+)', LINE) or [','.join(Q.SETS)])[0].split(','); MAIN = dict(kiem='kiem', riu='riu', cung='cung', dao='dao_r', gay='gay'); HOLD = dict(kiem='rHand', riu='rHand', cung='lHand', dao='rHand', gay='rHand'); SPOT = lambda i: (-2400 + 1200 * i, -1500)
class Try:
    def __init__(s): s.t0 = time.time(); s.i = -1; s.mode = 'begin'; s.shot = None; s.h = unreal.register_slate_post_tick_callback(s.safe); levels.editor_request_begin_play()
    def safe(s, dt):
        try: s.tick(dt)
        except Exception: w(traceback.format_exc()); s.end()
    def end(s): unreal.unregister_slate_post_tick_callback(s.h); w('END after %.0f s' % (time.time() - s.t0)); say('DONE tried the fight'); levels.editor_request_end_play(); unreal.SystemLibrary.quit_editor()
    def take(s, name, yaw, pitch=-8): s.shot = ('%s/dau_%s_%s.png' % (L.OUT, WHO[s.i], name), yaw, pitch, 0)
    def tick(s, dt):
        W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); now = time.time()
        if now - s.t0 > 185: w('too long, in', s.i, s.mode); return s.end()
        p = GS.get_player_character(W, 0) if W else None
        if not p: return
        if s.shot:      # the world stands nearly still while the picture is taken
            f, yaw, pitch, n = s.shot; GS.set_global_time_dilation(W, .002); GS.get_player_controller(W, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw)); s.shot = (f, yaw, pitch, n + 1)
            if n == 5: os.path.exists(f) and os.remove(f); unreal.SystemLibrary.execute_console_command(W, 'HighResShot 1600x900 filename="%s"' % f); s.t2 = now
            if n > 5 and (os.path.exists(f) and now - s.t2 > .6 or now - s.t2 > 12): w('   picture', os.path.basename(f), os.path.exists(f)); s.shot = None; GS.set_global_time_dilation(W, 1.)
            return
        g = GS.get_time_seconds(W); V = p.get_editor_property
        if s.mode == 'begin':
            if now - s.t0 > 12: s.wolves = sorted(GS.get_all_actors_of_class(W, unreal.load_asset(TO + '/Di/BP_Soi').generated_class()), key=lambda a: a.get_actor_location().x); w('wolves', [(a.get_name(), a.get_actor_location().x) for a in s.wolves], 'camera', [str(c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA)) for c in (s.wolves[0].mesh, s.wolves[0].capsule_component)]); s.next(p, g)
            return
        name = WHO[s.i]; k = Q.SETS.index(name); wolf = s.wolves[k] if k < len(s.wolves) else None; alive = wolf and unreal.SystemLibrary.is_valid(wolf) and not wolf.get_editor_property('Chet'); far = p.get_distance_to(wolf) if alive else 9999; armed = V('Tay'); t = g - s.at; c = p.mesh; piece = V(MAIN[name]); hand = str(piece.get_attach_socket_name()) == HOLD[name]; ev = lambda *a: w('  %5.2f s' % t, *a)
        if g != s.last: q = p.get_actor_location(); s.rows.append((g, s.mode, q.y, *[v for b in ('lFoot', 'rFoot', 'pelvis') for v in (c.get_socket_location(b).y,)], p.get_velocity().length())); s.last = g
        if armed != s.was: ev('weapon %s, wolf %.0f cm away, speed %.0f, on bone %s' % ('IN HAND' if armed else 'PUT AWAY', far, p.get_velocity().length(), piece.get_attach_socket_name())); s.was = armed; s.turns.append((armed, t, far)); s.rut = [(g + x, y) for x, y in ((0, 'a'), (.06, 'b'), (.12, 'c'), (.2, 'd'), (.3, 'e'))] if '-Rut' in LINE and armed and name != 'gay' else []; (armed and name != 'gay' and not s.rut) and s.take('rut', 215)      # -Rut: a strip of the draw from his right
        if getattr(s, 'rut', None):
            if g >= s.rut[0][0]: s.take('rut' + s.rut.pop(0)[1], 325, -6)
            return
        hp = wolf.get_editor_property('Mau') if alive else 0
        if hp != s.hp: ev('wolf has %.0f left' % hp); s.hp = hp
        if V('Dinh') != s.bites: ev('he is bitten'); s.bites = V('Dinh')
        run = lambda yes, r=True: (p.set_editor_property('Run', r), yes and p.add_movement_input(unreal.Vector(0, 1, 0), 1., False))
        if s.mode == 'come':      # he walks, then runs up to it
            run(True, t > 1.5)
            if armed and name != 'gay' and far > 720 and t > 1.4: w('  FAULT armed with no foe near')
            if t > 1.2 and 'di' not in s.done: s.done.add('di'); ev('stowed on %s' % piece.get_attach_socket_name()); s.take('di', 135 if name != 'cung' else 60)
            if far < (560 if name == 'cung' else 250): s.mode = 'fight'; s.t_ = g; ev('fight begins')
            if t > 14: w('  FAULT no wolf came'); s.mode = 'leave'; s.t_ = g
        elif s.mode == 'fight':
            p.set_editor_property('Danh', g - s.t_ > .9); n = V('Dem')
            if armed and not hand and name != 'gay': w('  FAULT armed but on %s' % piece.get_attach_socket_name())
            if armed and 'the' not in s.done and g - s.t_ > .75: s.done.add('the'); s.take('the', 205)
            if n != s.dem: s.dem = n; s.blow = (g + V('Luc') - .03, n); s.count += 1
            if '-Dai' in LINE and n != s.old: s.old = n; s.go = [(g + x, '%d%s' % (n, y)) for x, y in ((.06, 'a'), (.16, 'b'), (.26, 'c'), (.38, 'd'), (.52, 'e'))] if ('dai%d' % n) not in s.done else []; s.done.add('dai%d' % n)
            if '-Dai' in LINE and alive and g - s.t_ < 14:
                if s.go and g >= s.go[0][0]: s.take('dai' + s.go.pop(0)[1], 200, -6)
                return
            if s.blow and g >= s.blow[0]: ('don%d' % s.blow[1]) in s.done or s.take('don%d' % s.blow[1], 20 if s.blow[1] == 2 else 200, -6); s.done.add('don%d' % s.blow[1]); s.blow = None
            if not alive or g - s.t_ > 14: ev('fight over, wolf alive: %s, %d blows' % (bool(alive), s.count)); p.set_editor_property('Danh', False); s.mode = 'leave'; s.t_ = g; s.take('het', 215)
        elif s.mode == 'leave':
            run(True)
            if (not armed or name == 'gay') and g - s.t_ > 5.2: s.mode = 'rest'; s.t_ = g; s.take('cat', 150)
            if g - s.t_ > 9: w('  FAULT never put away'); s.mode = 'rest'; s.t_ = g
        elif s.mode == 'rest':
            if g - s.t_ > .4: s.report(name); s.next(p, g)
    def next(s, p, g):
        s.i += 1
        if s.i == len(WHO): s.mode = 'over'; return s.end()
        k = Q.SETS.index(WHO[s.i]); x, y = SPOT(k); p.set_actor_location(unreal.Vector(x, y, 100), False, True); p.set_editor_property('Muon', k); p.set_editor_property('Yen', -100.); s.at = g; s.last = g; s.mode = 'come'; s.rows = []; s.was = False; s.turns = []; s.done = set(); s.hp = 100.; s.bites = p.get_editor_property('Dinh'); s.dem = 0; s.old = 0; s.go = []; s.blow = None; s.count = 0; w('==', WHO[s.i])
    def report(s, name):      # do the legs go on evenly while the hands draw and put away?
        r = [q for q in s.rows if q[1] == 'leave' and q[6] > 500]; e = []
        for j, f in ((3, 'l'), (4, 'r')):
            y = [(q[0], q[j] - q[5]) for q in r]
            for i, (t, v) in enumerate(y):
                if v > 5 and v == max(b for a, b in y[max(0, i - 40):i + 41] if abs(a - t) < .2) and r[0][0] + .3 < t < r[-1][0] - .2: e.append((t, f))
        e.sort(); gap = [round((b[0] - a[0]) * 1000) for a, b in zip(e, e[1:])]; w('  running on while he puts it away: steps %s, ms apart %s' % (''.join(f for _, f in e), gap))
try:
    levels.load_level(TO + '/San_dau'); [actors.destroy_actor(a) for a in actors.get_all_level_actors() if 'BP_Soi' in a.get_class().get_name()]; cls = unreal.load_asset(TO + '/Di/BP_Soi').generated_class(); fl = max((a for a in actors.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)), key=lambda a: a.get_actor_bounds(False)[1].x); w('floor', fl.get_actor_label(), fl.get_actor_bounds(False))
    for i, n in enumerate(Q.SETS): x, y = SPOT(i); a = actors.spawn_actor_from_class(cls, unreal.Vector(x, y + 2300, 70), unreal.Rotator(roll=0, pitch=0, yaw=-90)); a.set_editor_property('Thay', 1150.)
    T_ = Try()
except Exception: w(traceback.format_exc()); unreal.SystemLibrary.quit_editor()
