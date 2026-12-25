"""The built creatures in Unreal: import, a small clearing, each in several moves, pictures into anh/ue-*.png, then the editor closes.
UnrealEditor.exe AvalonQuai.uproject -ExecCmds="py E:/AI/Avalon-Quai/dung_quai.py"      giu.txt beside it = the editor stays open"""
import json, os, random, time, traceback
import unreal
HERE = 'E:/AI/Avalon-Quai'; TAI = 'E:/AI/Avalon-Rung/Tai'; ROOT = '/Game/Quai'; LOG = open(HERE + '/dung_quai.txt', 'w', encoding='utf8'); T0 = time.time()
def say(*a): LOG.write('%.0fs ' % (time.time() - T0) + ' '.join(map(str, a)) + '\n'); LOG.flush()
lib = unreal.EditorAssetLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools(); mel = unreal.MaterialEditingLibrary; levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
def bring(files):
    l = []
    for f, to in files:
        t = unreal.AssetImportTask()
        for k, v in dict(filename=f, destination_path=to, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
        l.append(t)
    tools.import_asset_tasks(l)
def creature(who):
    to = ROOT + '/' + who; f = HERE + '/glb/%s.glb' % who; mark = HERE + '/glb/%s.vao' % who
    if not (lib.does_directory_exist(to) and lib.list_assets(to, True) and os.path.exists(mark) and os.path.getmtime(mark) > os.path.getmtime(f)): bring([(HERE + '/glb/%s.glb' % who, to)]); open(mark, 'w').close()
    body, moves = None, {}
    for p in lib.list_assets(to, True):
        o = lib.load_asset(p)
        if isinstance(o, unreal.SkeletalMesh): body = o
        elif isinstance(o, unreal.AnimSequence): moves[next((m for m in ('attack1', 'attack2', 'idle', 'walk', 'run', 'howl', 'hit', 'die') if m in o.get_name().lower()), o.get_name())] = o
        elif isinstance(o, unreal.MaterialInterface): say('  material', o.get_name(), type(o).__name__)
        elif isinstance(o, unreal.Texture2D): say('  picture', o.get_name(), o.blueprint_get_size_x(), 'srgb', o.get_editor_property('srgb'), o.get_editor_property('compression_settings'))
    b = body.get_bounds(); say(who, 'half size cm', b.box_extent, 'slots', [str(s.get_editor_property('material_slot_name')) for s in body.get_editor_property('materials')], 'moves', {k: round(v.get_play_length(), 2) for k, v in moves.items()}); lib.save_directory(to, False, True); return body, moves
def ground():
    to = ROOT + '/Dat'; bring([('%s/chat/forest_leaves_02/%s.jpg' % (TAI, k), to) for k in ('Diffuse', 'nor_dx', 'Rough')]); m = tools.create_asset('M_Dat', to, unreal.Material, unreal.MaterialFactoryNew()) if not lib.does_asset_exist(to + '/M_Dat') else lib.load_asset(to + '/M_Dat'); mel.delete_all_material_expressions(m)
    n = lib.load_asset(to + '/nor_dx'); n.set_editor_property('srgb', False); n.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP); r = lib.load_asset(to + '/Rough'); r.set_editor_property('srgb', False)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0); uv.set_editor_property('u_tiling', 48); uv.set_editor_property('v_tiling', 48)
    for k, prop, out, y, st in (('Diffuse', unreal.MaterialProperty.MP_BASE_COLOR, 'RGB', 0, None), ('nor_dx', unreal.MaterialProperty.MP_NORMAL, 'RGB', 300, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), ('Rough', unreal.MaterialProperty.MP_ROUGHNESS, 'R', 600, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)):
        s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, y); s.set_editor_property('texture', lib.load_asset(to + '/' + k)); st and s.set_editor_property('sampler_type', st); mel.connect_material_expressions(uv, '', s, 'UVs'); mel.connect_material_property(s, out, prop)
    mel.recompile_material(m); lib.save_directory(to, False, True); return m
def light(cls, name, at=(0, 0, 0), rot=(0, 0, 0)): a = actors.spawn_actor_from_class(cls, unreal.Vector(*at), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])); a.set_actor_label(name); return a
def put(c, **k):
    for a, v in k.items():
        try: c.set_editor_property(a, v)
        except Exception as e: say('not set', a, e)
class Go:
    """one step a tick, so that the editor lives between them"""
    def __init__(s): s.todo = [s.make, s.scene]; s.shots = []; s.wait = 0; s.h = unreal.register_slate_post_tick_callback(s.tick); s.step = None; s.busy = False
    def tick(s, dt):
        if s.busy: return
        s.busy = True
        try:
            if s.todo: s.todo.pop(0)()
            elif s.step or s.shots: s.photo()
            else: s.end()
        except Exception: say(traceback.format_exc()); s.end()
        s.busy = False
    def make(s):
        s.got = {w: creature(w) for w in ('soi_0', 'coc_dam_0')}; s.mat = ground()
    def scene(s):
        levels.new_level(ROOT + '/BaiThu')
        for a in actors.get_all_level_actors(): actors.destroy_actor(a)      # the level of an earlier run opens with all that stood in it
        g = actors.spawn_actor_from_object(lib.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector()); g.set_actor_scale3d(unreal.Vector(120, 120, 1)); g.static_mesh_component.set_material(0, s.mat)
        sun = light(unreal.DirectionalLight, 'MatTroi', rot=(0, -40, 150)); put(sun.light_component, intensity=4.5, light_color=unreal.Color(r=255, g=240, b=220), atmosphere_sun_light=True); light(unreal.SkyAtmosphere, 'Troi'); sky = light(unreal.SkyLight, 'AnhTroi'); put(sky.light_component, real_time_capture=True, intensity=1.6)
        fog = light(unreal.ExponentialHeightFog, 'Suong'); put(fog.component, fog_density=.035, fog_height_falloff=.12, enable_volumetric_fog=True); pp = light(unreal.PostProcessVolume, 'Mau'); put(pp, unbound=True); q = pp.get_editor_property('settings')
        for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_bias=0., auto_exposure_min_brightness=1., auto_exposure_max_brightness=6.).items(): put(q, **{'override_' + k: True, k: v})
        pp.set_editor_property('settings', q); trees = []
        for n, at, yaw, k in (('tree_stump_01', (-330, 170, 0), 40, 1.), ('dead_tree_trunk', (-420, -330, 0), 70, 1.), ('rock_moss_set_01', (-620, 480, 0), 20, 1.), ('fern_02', (-210, -230, 0), 0, 1.5), ('fern_02', (-290, 200, 0), 90, 1.6)):
            to = ROOT + '/Canh/' + n
            if not lib.does_directory_exist(to): bring([(TAI + '/mau/%s/%s.gltf' % (n, n), to)])
            for p in lib.list_assets(to, True):
                o = lib.load_asset(p)
                if isinstance(o, unreal.StaticMesh): a = actors.spawn_actor_from_object(o, unreal.Vector(*at), unreal.Rotator(0, 0, yaw)); a.set_actor_scale3d(unreal.Vector(k, k, k))
        # who, move, where in it, place, turned
        s.cast = {}
        for name, who, move, at_, xy, yaw in (('soi_dung', 'soi_0', 'idle', .2, (0, 0), 0), ('coc_dung', 'coc_dam_0', 'idle', .2, (0, 330), 0), ('soi_chay', 'soi_0', 'run', .36, (0, 1500), 0), ('soi_can', 'soi_0', 'attack1', .55, (0, 1800), 0), ('soi_hu', 'soi_0', 'howl', .5, (0, 2100), 0), ('coc_luoi', 'coc_dam_0', 'attack1', .5, (0, 2420), 0), ('coc_nhay', 'coc_dam_0', 'attack2', .5, (0, 2740), 0)):
            body, moves = s.got[who]; a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(xy[0], xy[1], 0)); a.set_actor_label(name); a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw - 90), False); c = a.skeletal_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_skinned_asset_and_update(body); c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            clip = moves[move]; play = move in ('idle',); c.override_animation_data(clip, True, play, clip.get_play_length() * at_, 1.); c.set_update_animation_in_editor(True); s.cast[name] = a
        levels.save_current_level(); say('scene stands')
        # a body from Godot looks along +Y once it is in here: turned by -90 it looks along +X, to the cameras
        for name, eye, to, fov in (('hai', (640, 60, 150), (0, 165, 72), 46), ('hai-ngang', (330, -420, 120), (0, 150, 55), 45), ('soi', (430, -270, 125), (0, 0, 82), 40), ('soi-mat', (240, -110, 130), (70, 0, 118), 30), ('coc', (300, 150, 85), (0, 330, 42), 34), ('coc-sau', (-330, 480, 110), (0, 330, 42), 34), ('dong-tac', (1150, 2120, 240), (0, 2120, 70), 70)): s.shots.append((name, unreal.Vector(*eye), unreal.Vector(*to), fov))
        s.cam = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector()); s.cam.camera_component.set_editor_property('constrain_aspect_ratio', False)
    def photo(s):
        now = time.time()
        if s.step is None:
            n, eye, to, fov = s.shots.pop(0); s.name = n; s.file = HERE + '/anh/ue-%s.png' % n; os.path.exists(s.file) and os.remove(s.file); rot = unreal.MathLibrary.find_look_at_rotation(eye, to); s.cam.set_actor_location_and_rotation(eye, rot, False, False); s.cam.camera_component.set_field_of_view(fov); levels.editor_set_game_view(True); levels.editor_set_viewport_realtime(True); ed.set_level_viewport_camera_info(eye, rot); s.step = 'wait'; s.t = now; s.beat = []; s.need = 40 if n == 'hai' else 6
        s.beat = (s.beat + [now])[-31:]
        if s.step == 'wait' and now - s.t > s.need and (now - s.beat[0] < 6 or now - s.t > 60): say(s.name, 'frames a second %.0f' % (30 / max(now - s.beat[0], .001))); unreal.AutomationLibrary.take_high_res_screenshot(1440, 810, s.file, s.cam); s.step = 'shoot'; s.t = now
        elif s.step == 'shoot' and (os.path.exists(s.file) and now - s.t > 2 or now - s.t > 200): say(s.name, os.path.exists(s.file)); s.step = None
    def end(s):
        unreal.unregister_slate_post_tick_callback(s.h); say('ALL DONE'); LOG.close()
        if not os.path.exists(HERE + '/giu.txt'): unreal.SystemLibrary.quit_editor()
GO = Go()
