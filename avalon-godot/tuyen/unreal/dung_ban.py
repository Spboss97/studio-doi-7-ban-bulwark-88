"""A map of the game itself in Unreal, thing by thing where it stands in Godot, and pictures from the views of goc.json. Before it: xuat.gd, goi_glb.py into Nguon-MAP/.
UnrealEditor.exe AvalonThu.uproject -ExecCmds="py E:/AI/Avalon-Unreal/dung_ban.py" -Ban=mo-dau-song-ru"""
import json, os, re, sys, time, traceback
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dung_map as D, dung_lang as L
from dung_map import lib, actors, levels
from dung_lang import say
MAP = re.search(r'-Ban=([\w-]+)', L.LINE).group(1); SRC = '%s/Nguon-%s' % (HERE, MAP); D.ROOT = ROOT = '/Game/' + MAP.replace('-', '_'); D.M = M = json.load(open(SRC + '/map.json')); D.W = W = M['wide']; VIEWS = json.load(open(HERE + '/goc.json'))[MAP]; SLOTS = sorted(list(D.KIND) + ['grass', 'plant', 'ground'], key=len, reverse=True)
FOLK = dict(mari='mari', nesta='nesta', carys='carys', dan_0='woman', dan_1='farmer', dan_2='granny')
def floor(x, z): return next((h for a, b, h in M.get('floors', []) if abs(a - x) < .01 and abs(b - z) < .01), 0)
def build():
    L.fresh(ROOT + '/Ban'); say('begin ' + MAP); n = len(M['meshes']); D.bring([(SRC + '/ground.png', ROOT + '/Tex'), (SRC + '/grass.png', ROOT + '/Tex')]); mats = {k: D.material(k) for k in SLOTS + ['water']}; mesh = []; t0 = time.time(); have = lib.does_directory_exist(ROOT + '/Mesh/m_%d' % (n - 1)) and '-Moi' not in L.LINE
    if not have: D.bring([(SRC + '/m_%d.glb' % i, ROOT + '/Mesh/m_%d' % i) for i in range(n)]); say('brought in, %.0f s' % (time.time() - t0))
    for i in range(n):
        o = next((q for q in (lib.load_asset(p) for p in lib.list_assets(ROOT + '/Mesh/m_%d' % i, True)) if isinstance(q, unreal.StaticMesh)), None); mesh.append(o)
        if o is None: say('no mesh %d' % i); continue
        if have: continue
        new = []
        for s in list(o.get_editor_property('static_materials')):
            q = str(s.get_editor_property('material_slot_name')).lower(); t = q if q in SLOTS else next((x for x in SLOTS if x in q), None)
            if t: s.set_editor_property('material_interface', mats[t])
            else: say('mesh %d: slot unknown: %s' % (i, q))
            new.append(s)
        o.set_editor_property('static_materials', new); s = o.get_editor_property('nanite_settings')
        if not s.get_editor_property('enabled'): s.set_editor_property('enabled', True); o.set_editor_property('nanite_settings', s)
    say('%d meshes dressed' % len([q for q in mesh if q])); sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; count = 0; together = {}
    for p in M['places']: together.setdefault(p['mesh'], []).extend(p['at'])
    for i, at in together.items():
        if mesh[i] is None: continue
        name = '%s_%d' % (M['meshes'][i]['kind'], i); count += len(at)
        if len(at) == 1: t = D.place(at[0]); a = actors.spawn_actor_from_object(mesh[i], t.translation); a.set_actor_transform(t, False, False); a.set_actor_label(name); continue
        a = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector()); a.set_actor_label(name); h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.InstancedStaticMeshComponent)); c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); c.set_static_mesh(mesh[i]); c.add_instances([D.place(q) for q in at], False, True)
    say('%d copies stand' % count)
    for x, y, z, w, d in M['water']: a = actors.spawn_actor_from_object(lib.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector(x * 100, (z + d / 2 - 2000) * 100, y * 100)); a.set_actor_scale3d(unreal.Vector(8000, 4000, 1)); a.static_mesh_component.set_material(0, mats['water']); a.set_actor_label('water')      # out to the horizon
    L.M = dict(people=[dict(who=FOLK[q[0]], eye=[q[1], floor(q[1], q[2]), q[2]], yaw=-q[3], clip='work' if len(q) > 4 and q[4] == 'work' else 'talk', rate=1.0) for q in M.get('folk', []) if q[0] in FOLK]); got = L.bring_people({k: L.material(k) for k in L.PEOPLE})
    for q in L.M['people']:
        if q['who'] not in got: continue
        o, an = got[q['who']]; a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, L.U3(q['eye'])); a.set_actor_label('nguoi_' + q['who']); a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=q['yaw']), False); c = a.skeletal_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_skinned_asset_and_update(o); clip = an.get(q['clip']) or an.get('idle')
        if clip: c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.override_animation_data(clip, True, True, 0.3, 1.0); c.set_update_animation_in_editor(True)
    sun = next((l for l in M['lights'] if l['kind'] == 'DirectionalLight3D'), None); z = sun['at'][6:9] if sun else [.5, .7, .4]
    a = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 3000), unreal.MathLibrary.make_rot_from_x(unreal.Vector(-z[0], -z[2], -z[1]))); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(6.5); c.set_editor_property('atmosphere_sun_light', True); c.set_editor_property('light_source_angle', 1.0)
    actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector()); a = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1000)); a.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.light_component.set_editor_property('real_time_capture', True); a.light_component.set_intensity(3.0)
    a = actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector()); f = a.component; f.set_editor_property('fog_density', .015); f.set_editor_property('enable_volumetric_fog', True); actors.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector())
    v = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector()); v.set_editor_property('unbound', True); s = v.get_editor_property('settings')
    for k, x in dict(auto_exposure_min_brightness=1.2, auto_exposure_max_brightness=1.8, auto_exposure_bias=.35, local_exposure_shadow_contrast_scale=.8, bloom_intensity=.4).items(): L.put_(s, k, x)
    v.set_editor_property('settings', s)
    for l in M['lights']:
        if l['kind'] != 'OmniLight3D': continue
        o = l['at'][9:12]; a = actors.spawn_actor_from_class(unreal.PointLight, L.U3(o)); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS); c.set_intensity(l['energy'] * 7); c.set_light_color(unreal.LinearColor(*[q ** 2.2 for q in l['colour']], 1)); c.set_attenuation_radius(max(l['wide'], 2) * 130)
    import math
    for k, (e, to, fov) in enumerate(VIEWS): a = actors.spawn_actor_from_class(unreal.CameraActor, L.U3(e)); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(L.U3(e), L.U3(to)), False); a.set_actor_label('Canh_%d' % k); a.camera_component.set_field_of_view(math.degrees(2 * math.atan(math.tan(math.radians(fov / 2)) * 16 / 9))); a.camera_component.set_editor_property('constrain_aspect_ratio', False)
    [os.remove(L.OUT + '/' + f) for f in os.listdir(L.OUT) if f.startswith(MAP + '-unreal_')]; lib.save_directory(ROOT, False, True); levels.save_current_level(); say('SAVED')
try: build(); shots = L.Shots(MAP + '-unreal')
except Exception: say(traceback.format_exc()); unreal.SystemLibrary.quit_editor()
