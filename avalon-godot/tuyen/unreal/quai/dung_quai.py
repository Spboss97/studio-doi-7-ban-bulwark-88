"""Creatures of the game (nang_cap.py) put into a copy of the autumn forest: import, stuffs, a free place in the forest, pictures into anh/ue-*.png, then the editor closes.
UnrealEditor.exe AvalonQuai.uproject -ExecCmds="py E:/AI/Avalon-Quai/dung_quai.py"      giu.txt beside it = the editor stays open; the copied level itself is not saved, the one with the creatures is /Game/Quai/RungQuai"""
import importlib, json, math, os, sys, time, traceback
import unreal
HERE = 'E:/AI/Avalon-Quai'; ROOT = '/Game/Quai'; LOG = open(HERE + '/dung_quai.txt', 'w', encoding='utf8'); T0 = time.time(); sys.path.append(HERE)
import chat_quai; importlib.reload(chat_quai)
def say(*a): LOG.write('%.0fs ' % (time.time() - T0) + ' '.join(map(str, a)) + '\n'); LOG.flush()
V = unreal.Vector; lib = unreal.EditorAssetLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools(); levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
WHO = {'phu_02_0': 'oak', 'ta_soi_0': 'wolf'}; NAMES = ('attack1', 'attack2', 'attack3', 'idle', 'walk', 'run', 'howl', 'hit', 'die', 'stun')
def creature(who):
    to = ROOT + '/' + who; f = HERE + '/glb/%s.glb' % who; mark = HERE + '/glb/%s.vao' % who
    if not (lib.does_directory_exist(to) and lib.list_assets(to, True) and os.path.exists(mark) and os.path.getmtime(mark) > os.path.getmtime(f)):
        t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f, destination_path=to, automated=True, replace_existing=True, save=False).items()]; tools.import_asset_tasks([t]); open(mark, 'w').close()
    body, moves = None, {}
    for p in lib.list_assets(to, True):
        o = lib.load_asset(p)
        if isinstance(o, unreal.SkeletalMesh): body = o
        elif isinstance(o, unreal.AnimSequence): moves[next((m for m in NAMES if m in o.get_name().lower()), o.get_name())] = o
    b = body.get_bounds(); l = body.get_editor_property('materials'); new = []
    for s in l:
        n = str(s.get_editor_property('material_slot_name')); k = n.split('M_')[-1]; q = s.copy(); q.set_editor_property('material_interface', MATS.get(k)) if k in MATS else say('  no stuff for', n); new.append(q)
    body.set_editor_property('materials', new); say(who, 'half size cm', [round(x) for x in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], [str(s.get_editor_property('material_slot_name')) for s in l], {k: round(v.get_play_length(), 2) for k, v in moves.items()}); lib.save_directory(to, False, True); return body, moves
def hit(a, b):
    r = unreal.SystemLibrary.line_trace_single(ed.get_editor_world(), a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if not r: return None
    t = r.to_tuple(); who = next((x for x in t if isinstance(x, unreal.Actor)), None); return t[4], who      # where, whom
def free_places():      # open ground: seen from above there is only ground around it
    land = {}; R = 22
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            h = hit(V(x * 100, y * 100, 4000), V(x * 100, y * 100, -600)); land[x, y] = h[0].z if h and h[1] and 'Landscape' in h[1].get_class().get_name() and h[0].z > -35 else None
    bad = [k for k, v in land.items() if v is None]; l = []
    for (x, y), z in land.items():
        if z is None or max(abs(x), abs(y)) > R - 5: continue
        d = min(math.hypot(x - a, y - b) for a, b in bad) if bad else 9; near = [land[x + i, y + j] for i in (-2, 0, 2) for j in (-2, 0, 2) if land.get((x + i, y + j)) is not None]; l.append((min(d, 5.) - (max(near) - min(near)) / 60 - .06 * math.hypot(x, y), x, y, z, d))
    l.sort(reverse=True); say('ground', len(land) - len(bad), 'of', len(land), 'best', [tuple(round(q, 1) for q in a) for a in l[:4]]); a = l[0]; b = next((q for q in l if 4.2 < math.hypot(q[1] - a[1], q[2] - a[2]) < 6.5), l[1]); return a, b
class Go:
    """one step a tick, so that the editor lives between them"""
    def __init__(s): s.todo = [s.stuff, s.make, s.scene]; s.shots = []; s.h = unreal.register_slate_post_tick_callback(s.tick); s.step = None; s.busy = False
    def tick(s, dt):
        if s.busy: return
        s.busy = True
        try:
            if s.todo: s.todo.pop(0)()
            elif s.step or s.shots: s.photo()
            else: s.end()
        except Exception: say(traceback.format_exc()); s.end()
        s.busy = False
    def stuff(s):
        global MATS; MATS = {n: chat_quai.make(n) for n in chat_quai.STUFF}; say('stuffs', len(MATS))
    def make(s): s.got = {w: creature(w) for w in WHO}
    def pose(s, name, move, at):
        body, moves = s.got[name]; clip = moves[move]; c = s.cast[name].skeletal_mesh_component; c.override_animation_data(clip, True, False, clip.get_play_length() * at, 1.); c.set_update_animation_in_editor(True); c.set_animation(clip); c.set_position(clip.get_play_length() * at, False)
    def scene(s):
        LV = ROOT + '/RungQuai'; ok = levels.load_level('/Game/Rung/AmberFord'); say('forest', ok, len(actors.get_all_level_actors())); a, b = free_places(); s.cast = {}; s.at = {}
        sun = math.degrees(math.atan2(-.64, .46)); s.az = min((sun + 55, sun - 55), key=lambda z: s.blocked(a, z)); say('camera from', round(s.az), 'blocked', s.blocked(a, s.az))
        for (who, tag), p in zip(WHO.items(), (a, b)):
            z = p[3]; k = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, V(p[1] * 100, p[2] * 100, z)); k.set_actor_label('Quai_' + who); k.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=s.az - 90 + (18 if tag == 'oak' else 42)), False); c = k.skeletal_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_skinned_asset_and_update(s.got[who][0]); c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); s.cast[who] = k; s.at[tag] = V(p[1] * 100, p[2] * 100, z); s.pose(who, 'idle', .1)
            if tag == 'oak':      # the fireflies in its hollow give light
                f = k.get_actor_right_vector(); q = actors.spawn_actor_from_class(unreal.PointLight, V(p[1] * 100, p[2] * 100, z + 190) + f * 62); q.set_actor_label('DomDom'); e = q.point_light_component; e.set_mobility(unreal.ComponentMobility.MOVABLE); [e.set_editor_property(n, v) for n, v in dict(intensity=.9, attenuation_radius=420., use_temperature=True, temperature=2100., cast_shadows=False).items()]; q.attach_to_component(c, 'chest', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        o, w = s.at['oak'], s.at['wolf']; m = (o + w) * .5; d = lambda az, far, up: V(math.cos(math.radians(az)) * far, math.sin(math.radians(az)) * far, up); Z = lambda v, z: V(v.x, v.y, v.z + z)
        s.shots = [('hai', m + d(s.az, 1120, 430), Z(m, 150), 40, {}), ('soi-rong', o + d(s.az, 820, 190), Z(o, 205), 36, {}), ('soi-rong-can', o + d(s.az + 12, 390, 230), Z(o, 235), 40, {}), ('soi-dau-dan', w + d(s.az + 4, 640, 210), Z(w, 135), 34, {}), ('soi-mat', w + d(s.az + 20, 400, 175) , Z(w, 140), 34, {}), ('danh', m + d(s.az, 1120, 430), Z(m, 150), 42, {'phu_02_0': ('attack3', .4), 'ta_soi_0': ('attack1', .5)}), ('hu', w + d(s.az - 40, 720, 130), Z(w, 160), 36, {'ta_soi_0': ('howl', .5), 'phu_02_0': ('walk', .3)}), ('game', m + V(1050, 1050, 1300), Z(m, 60), 40, {'ta_soi_0': ('run', .3), 'phu_02_0': ('walk', .3)})]
        s.cam = actors.spawn_actor_from_class(unreal.CameraActor, V()); s.cam.camera_component.set_editor_property('constrain_aspect_ratio', False)
    def blocked(s, a, z):
        o = V(a[1] * 100, a[2] * 100, a[3] + 170); n = 0
        for w in (-18, -9, 0, 9, 18): q = math.radians(z + w); n += bool(hit(o, o + V(math.cos(q) * 1100, math.sin(q) * 1100, 60)))
        return n
    def photo(s):
        now = time.time()
        if s.step is None:
            n, eye, to, fov, poses = s.shots.pop(0); [s.pose(k, *v) for k, v in poses.items()]; g = hit(eye + V(0, 0, 400), eye - V(0, 0, 500)); eye = V(eye.x, eye.y, max(eye.z, g[0].z + 60)) if g and g[0].z < eye.z + 150 else eye; s.name = n; s.file = HERE + '/anh/ue-%s.png' % n; os.path.exists(s.file) and os.remove(s.file); s.rot = unreal.MathLibrary.find_look_at_rotation(eye, to); s.cam.set_actor_location_and_rotation(eye, s.rot, False, False); s.cam.camera_component.set_field_of_view(fov); levels.editor_set_game_view(True); levels.editor_set_viewport_realtime(True); ed.set_level_viewport_camera_info(eye, s.rot); s.step = 'wait'; s.t = now; s.beat = []; s.need = 60 if n == 'hai' else 8
        s.beat = (s.beat + [now])[-31:]
        if s.step == 'wait' and now - s.t > s.need and (now - s.beat[0] < 6 or now - s.t > 120): say(s.name, 'frames a second %.0f' % (30 / max(now - s.beat[0], .001))); unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, s.file, s.cam); s.step = 'shoot'; s.t = now
        elif s.step == 'shoot' and (os.path.exists(s.file) and now - s.t > 2 or now - s.t > 120): say(s.name, os.path.exists(s.file)); s.step = None
    def end(s):
        unreal.unregister_slate_post_tick_callback(s.h); say('ALL DONE'); LOG.close()
        if not os.path.exists(HERE + '/giu.txt'): unreal.SystemLibrary.quit_editor()
GO = Go()
