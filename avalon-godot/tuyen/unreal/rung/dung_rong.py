"""Amber Vale put together inside Unreal, out of rong.py's numbers and the parts of dung_rung.py: level /Game/Map/AmberVale/AmberVale. The first map (/Game/Rung/AmberFord) is not touched. go(say, stages...) as there.
Stages: flower_stuff, flowers (hoa.py), stuff, bodies(only), begin, ground, water, places, trees, scatter, light, village (the chair's Oakheart, lang/)."""
import json, math, os, sys, time, traceback
import unreal
import chat, nhap, dung_rung as d
from dung_rung import lib, actors, levels, V, P, put, folder, clear, spawn, mesh_of, dress, body, NAN, SRC, HERE
HOME = '/Game/Map/AmberVale'; LEVEL = HOME + '/AmberVale'; say = print; WATER = ('stream', 'brook_n', 'brook_e', 'pond_n', 'pond_e', 'sea'); AIR = ('drift', 'fly', 'q_flock')
_M = {}
def M():
    f = SRC + '/rong.json'; t = os.path.getmtime(f)
    if _M.get('t') != t: _M.update(t=t, m=json.load(open(f)))
    return _M['m']
def bark(): chat.rock('M_VoThongBa', 'pine_bark', size=1.7, moss=-1., tint=(.80, .78, .76, 1), bite=1.6, dry=1.); lib.save_asset(chat.HOME + '/M_VoThongBa')
def seawater(): chat.sea(); lib.save_asset(chat.HOME + '/M_Bien')
mat = lambda n: lib.load_asset(chat.HOME + '/' + n)
def stuff(): nhap.surfaces(say); nhap.models(['lambis_shell'], say); chat.ground(); chat.rock('M_Da', moss=.52, tint=(.92, .90, .86, 1)); chat.rock('M_DaXay', size=1.5, moss=.42, tint=(.95, .92, .84, 1)); chat.vale(); fir_stuff(); lib.save_directory(chat.HOME, False, True); say('stuff')
def fir_stuff():      # the photographed firs
    T = d.MAU + 'fir_tree_01/fir_tree_01/Textures/fir_tree_01_'; cut = next(p.split('.')[0] for p in lib.list_assets(d.MAU + 'fir_tree_01/fir_tree_01/Textures') if 'twig_diff' in p)
    chat.card('M_ThongThat', (cut, T + 'twig_nor_gl', None), (.82, .90, .70, 1), .12, 0, .80, .4, .5, .6, .15)
    chat.rock('M_VoThongBa', 'pine_bark', size=1.7, moss=-1., tint=(.80, .78, .76, 1), bite=1.6, dry=1.)
    for n in 'abc':
        o = fir(n); s = o.get_editor_property('nanite_settings'); put(s, enabled=True, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); o.set_editor_property('nanite_settings', s); [o.set_material(i, mat('M_ThongThat')) for i, q in enumerate(o.static_materials) if 'twig' in str(q.material_slot_name)]
        [o.set_material(i, mat('M_VoThongBa')) for i, q in enumerate(o.static_materials) if 'trunk' in str(q.material_slot_name)]      # their trunks have no unwrapping that survives the import
    lib.save_directory(d.MAU + 'fir_tree_01', False, True)
fir = lambda n: lib.load_asset(d.MAU + 'fir_tree_01/fir_tree_01/StaticMeshes/fir_tree_01_%s_LOD0' % n)
def leafs(): nhap.surfaces(say); d.say = say; d.leaf_in(); d.plants(); fir_stuff(); lib.save_directory(chat.HOME, False, True); say('leaves and barks')
def land_stuff(): chat.ground(); chat.cliff(); lib.save_directory(chat.HOME, False, True); say('land and cliffs')
def houses(): nhap.surfaces(say); chat.houses(); lib.save_directory(chat.HOME, False, True); say('what houses are made of')
def furniture(): nhap.surfaces(say); chat.furniture(); lib.save_directory(chat.HOME, False, True); say('the furniture of Crowspire')
def burnt(): nhap.surfaces(say); chat.charred(); lib.save_directory(chat.HOME, False, True); say('burnt wood')
def fire(): nhap.surfaces(say); chat.fire(); chat.flame(); chat.glass(); lib.save_directory(chat.HOME, False, True); say('what burns')
def crow(): chat.crow(); lib.save_directory(chat.HOME, False, True); say('the stuffs of the cliffs and the fortress')
def bodies(only=None):
    m = M(); names = dict(bark='M_VoSoi', timber='M_Coc', plank='M_Van', cut='M_Cat', rope='M_Thung', iron='M_Sat', glow='M_Den', rock='M_Da', block='M_DaXay', leaf='M_La', shine='M_LaSang', stream='M_Suoi', lake='M_Ho', sea='M_Bien', sandrock='M_SaThach', bone='M_Xuong', coral='M_SanHo', drift='M_LaRoi', fly='M_DomDom', cliff='M_VachBien', litter='M_LaThat', leafage='M_LaBui', redleaf='M_LaThatSang', gothic='M_DaGothic', slate='M_NgoiDen', soil='M_DatMo', glass='M_KinhMau', daylight='M_KinhTrong', louvre='M_LaChop', dark='M_Toi', wax='M_Sap', feather='M_LongQua', cloth='M_CoVai', flame='M_NgonLua', blaze='M_LuaKhoi', spark='M_TanLua', than='M_Than', melt='M_SapChay', flock='M_DanQua', pane='M_CuaSo', carpet='M_ThamQua', banner='M_NhungTheu', carved='M_GoCham', spine='M_GaySach', oak='M_GoSoi', marble='M_CamThach', black='M_DaDen', charwood='M_GoChay', velvet='M_NhungDo', hide='M_DaThuoc', brass='M_DongThau', forged='M_SatRen', pewter='M_Thiec', steel='M_Thep'); table = {k: mat(v) for k, v in names.items()}
    l = [n for n in m['new'] if not only or any(n.startswith(o) for o in only)]; t = time.time(); k = 0; flat = ('brook', 'pond', 'sea_', 'drift', 'fly')
    for n in l:
        if time.time() - t > 400: say('more to do from ' + n); break
        nhap.bring([(SRC + '/%s.glb' % n, NAN + n)])
        for p in lib.list_assets(NAN + n, True):
            o = lib.load_asset(p)
            if not isinstance(o, unreal.StaticMesh): continue
            dress(o, table); s = o.get_editor_property('nanite_settings'); still = n in WATER + AIR or n.startswith(('lua_', 'tia')); put(s, enabled=not still); not still and n.startswith(('palm', 'hibiscus', 'dune', 'broadleaf', 'fallen', 'rust', 'ember')) and put(s, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); o.set_editor_property('nanite_settings', s); k += 1
            if n.startswith(tuple(m['solid'])): put(o.get_editor_property('body_setup'), collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    lib.save_directory(NAN, False, True); say('bodies', k, 'of', len(l))
def begin():
    if lib.does_asset_exist(LEVEL): levels.load_level(LEVEL)
    else: levels.new_level(LEVEL)
    say('level')
def ground():
    clear('Dat'); m = M(); L = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem); n, ny = m['n'], m['ny']; q = 200 * m['half'] / (n - 1); t = time.time()
    land = L.create_landscape(V(0, -(m['top'] + m['low']) * 50, 0), unreal.Rotator(), V(q, q, m['zs']), unreal.IntPoint((n - 1) // 63, (ny - 1) // 63), 1, 63, None); folder(land, 'Dat', 'Dat'); say('landscape', L.get_landscape_resolution(land), land.get_actor_bounds(False), '%.0f s' % (time.time() - t))
    e = land.get_edit_layers()[0]; name = e.get_name(); name = str(e.get_layer_name()) if hasattr(e, 'get_layer_name') else name
    import array; a = array.array('f'); a.frombytes(open(SRC + '/r_cao.f32', 'rb').read()); L.set_heightmap_data(land, name, [v * 100. for v in a]); back = L.get_heightmap_data(land, name); say('height', len(a), len(back), max(abs(a[i] * 100 - back[i]) for i in range(0, len(a), 9973)), '%.0f s' % (time.time() - t)); del back
    for k in ('Path', 'Gravel', 'Moss', 'Leaf', 'Earth', 'Sand'):
        i = '/Game/Rung/Lop/%s_LayerInfo' % k; f = lib.load_asset(i) if lib.does_asset_exist(i) else L.create_target_layer_info(k, '/Game/Rung/Lop'); land.add_target_layer(k, f); L.set_weightmap_data(land, name, k, d.floats('r_lop_%s.f32' % k))
    land.set_editor_property('landscape_material', mat('M_Dat')); lib.save_directory('/Game/Rung/Lop', False, True); say('ground %.0f s' % (time.time() - t))
def quiet(a, shade=False): c = a.static_mesh_component; c.set_collision_profile_name('NoCollision'); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(shade); return c
def water():
    clear('Nuoc'); m = M(); [quiet(spawn(body(n), V(0, 0, 0), name='Nuoc', label=n)) for n in WATER]
    quiet(spawn(lib.load_asset('/Engine/BasicShapes/Plane'), P(33, -8, m['level'] - .012), size=(40, 27, 1), name='Nuoc', label='Ho')).set_material(0, mat('M_Ho')); say('water')
SWAP = dict(d.SWAP, mount=('mountainside/mountainside', 1, 0, 1., 0.), canyon=('namaqualand_cliff_02/namaqualand_cliff_02', 1, 0, 1., 0.), face=('rock_face_01/rock_face_01', 1, 0, 2., 0.), stump_0=('tree_stump_01/tree_stump_01', 1, 0, 1., 0.), stump_1=('tree_stump_02/tree_stump_02', 1, 0, 1., 0.), shell_0=('lambis_shell/lambis_shell', 1, 0, 1., 0.))
SMALL = ('gold_0', 'gold_1', 'ember', 'blue', 'reed', 'fallen', 'rust', 'dune', 'star', 'shell', 'coral', 'hibiscus', 'broadleaf')
def places():
    clear('Vat'); m = M(); made = {}; n = 0; t = time.time()
    for p in m['places']:
        k = p['mesh']
        if k in WATER or k == 'lantern': continue
        size, z = p['size'], p['z']
        if k in SWAP: q = SWAP[k]; g = '%s/%s' % (q[0].split('_rock')[0], q[0]) if '_rock' in q[0] and '%' in q[0] else q[0]; i = n % q[1]; key = g % (i + q[2]) if '%' in g else g; o = made.get(key) or made.setdefault(key, mesh_of(key)); size *= q[3]; z += q[4]
        else: o = made.get(k) or made.setdefault(k, body(k))
        a = spawn(o, P(p['x'], p['y'], z), -p['yaw'], size, label=k, pitch=p['tilt']); n += 1
        if k in AIR: c = quiet(a); c.set_editor_property('bounds_scale', 2.)
        elif k.startswith(SMALL): quiet(a, k.startswith(('hibiscus', 'broadleaf')))
        elif k == 'road_stones': quiet(a, True)      # one body from the pass to the harbour: its box would fill the village
    lamps(m['lamps'], 'Vat'); [point(P(x, y, z), power, wide * 100., 'Vat', *more) for x, y, z, power, wide, *more in m.get('fires', [])]; burn(m)      # a lantern hangs on every post
    [window(P(x, y, z), P(x + nx, y + ny, z), w, h, 'Vat', *more) for x, y, z, nx, ny, w, h, *more in m.get('windows', [])]
    say('places', n, '%.0f s' % (time.time() - t))
def lamps(l, name):
    for x, y, z in l:
        for q in ('wooden_lantern_01', 'wooden_lantern_01_door', 'wooden_lantern_01_handle'):
            f = spawn(mesh_of('wooden_lantern_01/' + q), P(x, y, z - .2), 20, 1.25, name, 'Den').static_mesh_component; f.set_cast_shadow(False); q.endswith('handle') or f.set_material(1, mat('M_Lua'))
        point(P(x, y, z + .02), 24., 1100., name)
def plume():      # the engine's smoke lives in a plugin of the editor alone, a packed game would lose it: a copy of its own, with its stuff and picture
    a, b = '/NiagaraToolsets/Templates/', '/Game/Rung/Khoi/'; own = b + 'NS_Khoi'
    if lib.does_asset_exist(own): return lib.load_asset(own)
    if not lib.does_asset_exist(a + 'NS_Smoke_Plume'): return None
    t, m, s, e = [lib.duplicate_asset(a + p, b + q) for p, q in (('Textures/T_SmokeTile', 'T_Khoi'), ('Materials/M_SimpleSmoke', 'M_Khoi'), ('NS_Smoke_Plume', 'NS_Khoi'), ('EffectType/NET_Environment_Looping', 'NET_Khoi'))]
    mel = unreal.MaterialEditingLibrary; k = [q for q in mel.get_material_expressions(m) if isinstance(q, unreal.MaterialExpressionTextureBase)]; [q.set_editor_property('texture', t) for q in k]; mel.recompile_material(m); r = [q for q in unreal.ObjectIterator(unreal.NiagaraSpriteRendererProperties) if q.get_path_name().startswith(own + '.')]; [q.set_editor_property('material', m) for q in r]; s.set_editor_property('effect_type', e); say('smoke', len(k), 'pictures', len(r), 'cards'); lib.save_directory(b, False, True); return s
def burn(m, name='Vat'):      # the great fires: a body of flame, sparks above it, smoke of the engine's own (NiagaraToolsets), a light that trembles
    smoke = plume(); spark = body('tia'); lights = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.PointLight)]
    for i, (x, y, z, k, s, smoky) in enumerate(m.get('burns', [])):
        a = spawn(body('lua_%d' % k), P(x, y, z), 0, s, name, 'lua_%d' % k); c = quiet(a); put(c, cached_max_draw_distance=16000.) if 0 else None; a = spawn(spark, P(x, y, z + .3 * s), 0, 1., name, 'tan_lua'); c = quiet(a); put(c, bounds_scale=260., ld_max_draw_distance=6000.)
        if smoky and smoke: a = folder(actors.spawn_actor_from_object(smoke, P(x, y, z + (2.2 if k == 1 else 1.5) * s)), name, 'khoi_lua'); a.set_actor_scale3d(V(.8, .8, 1.) * (.9 if k == 1 else .65))
        l = min(lights, key=lambda a: unreal.MathLibrary.vector_distance(a.get_actor_location(), P(x, y, z + .6))); l = l if unreal.MathLibrary.vector_distance(l.get_actor_location(), P(x, y, z + .6)) < 350 else None
        if l: put(l.point_light_component, light_function_material=lib.load_asset(chat.HOME + '/M_BapBung_%d' % (i % 3)), light_function_scale=V(1, 1, 1), light_function_fade_distance=7000., affect_translucent_lighting=False, source_radius=22., soft_source_radius=40.), l.add_actor_world_offset(V(0, 0, -25. if k == 3 else 45. * s), False, False)      # the light stands in the flame's heart, not among the embers; it does not bleach the smoke
    say('fires', len(m.get('burns', [])))
def point(at, power, wide, name, warm=2150.):
    a = folder(actors.spawn_actor_from_class(unreal.PointLight, at), name, 'DenSang'); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); put(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=power, attenuation_radius=wide, use_temperature=True, temperature=warm, source_radius=6., soft_source_radius=12., volumetric_scattering_intensity=2.5, cast_shadows=False, max_draw_distance=9000., max_distance_fade_range=2000.); return c
def window(at, to, w, h, name, down=55., power=7., reach=7.5):      # what falls out of a lit window: a soft patch on the ground, a shaft in the mist. The high windows of the church throw it far and steep
    r = unreal.MathLibrary.make_rot_from_x(V(to.x - at.x, to.y - at.y, -down * unreal.MathLibrary.vector_distance(at, to) / 100.)); a = folder(actors.spawn_actor_from_class(unreal.RectLight, at, r), name, 'SangCuaSo'); c = a.rect_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); put(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=power, attenuation_radius=reach * 100., source_width=w * 100., source_height=h * 100., barn_door_angle=70., barn_door_length=12., use_temperature=True, temperature=2300., volumetric_scattering_intensity=3., cast_shadows=reach > 12, max_draw_distance=6500., max_distance_fade_range=1500.); return a
def clothe(a, o, k, hue, slots):      # leaves and bark of a grown tree
    c = a.get_component_by_class(unreal.MeshComponent); q = slots.get(o.get_name()) or slots.setdefault(o.get_name(), [str(e) for e in c.get_material_slot_names()])
    for i, e in enumerate(q): c.set_material(i, mat((('M_LaCam' if hue > .70 else 'M_LaXanh' if hue < .10 else 'M_LaVang') if k == 'gold' else ('M_ThongXanh' if hue > .45 else 'M_ThongGi')) if 'Foliage' in e else ('M_VoBach' if k == 'gold' else 'M_VoThong')))
GROWN = lambda k: [lib.load_asset('/Game/Rung/Cay/SM_%s_%d' % (k, i)) for i in range(6) if lib.does_asset_exist('/Game/Rung/Cay/SM_%s_%d' % (k, i))]
tall = lambda o: (lambda b: b.box_extent.z * 2 if hasattr(b, 'box_extent') else b.max.z - b.min.z)(o.get_bounds())
def trees():
    clear('Cay'); m = M(); t0 = time.time(); grown = lambda k: [lib.load_asset('/Game/Rung/Cay/SM_%s_%d' % (k, i)) for i in range(6) if lib.does_asset_exist('/Game/Rung/Cay/SM_%s_%d' % (k, i))]; birch, spruce = grown('Birch'), grown('Fir'); snag = [body('snag_%d' % i) for i in range(3)]; oaks = [body('oakg_%d' % i) for i in range(4)]; real = {n: fir(n) for n in 'abc'}; off = {n: ((o.get_bounding_box().max + o.get_bounding_box().min) * .5) for n, o in real.items()}; slots = {}; n = 0
    for t in m['trees']:
        k, z = t['kind'], t['size']
        if k == 'fir' and math.hypot(t['x'], t['y']) > 62 and t['n'] % 3: g = 'cbcca'[t['n'] % 5]; s = z * (.62 if g == 'a' else .72); a = math.radians(t['yaw']); c = off[g]; spawn(real[g], P(t['x'], t['y'], t['z']) - V((c.x * math.cos(a) - c.y * math.sin(a)) * s, (c.x * math.sin(a) + c.y * math.cos(a)) * s, 0), t['yaw'], s, 'Cay', 'fir'); n += 1; continue
        l = {'gold': birch, 'fir': spruce, 'snag': snag, 'oakg': oaks}[k]; o = l[t['n'] % len(l)]; a = spawn(o, P(t['x'], t['y'], t['z']), t['yaw'], z * {'gold': .72, 'fir': .44, 'snag': 1., 'oakg': 1.}[k], 'Cay', k); n += 1
        if k in ('snag', 'oakg'): continue
        clothe(a, o, k, t['hue'], slots)
    say('trees', n, '%.0f s' % (time.time() - t0))
def scatter():
    clear('DuoiTan'); t = time.time(); g = d.graph(HOME, chat.SEA + 25., chat.SEA - 30.); k = 4; w = 32000. / k
    for i in range(k):
        for j in range(-4, k):      # j < 0: the crow's land in the north
            x, y = (i + .5) * w - 16000, (j + .5) * w - 16000
            if j >= 0 and math.hypot(max(abs(x) - w / 2, 0), max(abs(y) - w / 2, 0)) > 15500: continue
            a = folder(actors.spawn_actor_from_class(unreal.PCGVolume, V(x, y, 500)), 'DuoiTan', 'DuoiTan_%d%d' % (i, j)); b = a.get_actor_bounds(False)[1]; q = a.get_actor_scale3d(); a.set_actor_scale3d(V(q.x * w / 2 / b.x, q.y * w / 2 / b.y, q.z * 4000 / b.z)); c = a.get_component_by_class(unreal.PCGComponent); c.set_graph(g); c.call_method('GenerateLocal', (True,))
    say('scatter %.0f s' % (time.time() - t))
PHOTOS = ('periwinkle_plant', 'dandelion_01', 'flower_heliophila', 'flower_gazania', 'flower_ursinia', 'flower_empodium', 'flower_stinkkruid')
def flower_stuff(): d.say = say; _flower_stuff()
def _flower_stuff():      # the sculpted flowers (hoa.py) and the photographed ones
    chat.leaf('M_Hoa', .30); chat.leaf('M_CoVang', .10); d.plants(); lib.save_directory(chat.HOME, False, True); table = {'leaf': mat('M_La'), 'leafage': mat('M_LaBui'), 'petal': mat('M_Hoa'), 'straw': mat('M_CoVang')}; names = sorted({f[:-4] for f in os.listdir(SRC) if f.endswith('.glb') and f.split('_')[0] in ('chuong', 'luu', 'cuc', 'anh', 'thach', 'co', 'nam', 'hong') and f[:-4].split('_')[-1].isdigit()})
    for n in names:
        nhap.bring([(SRC + '/%s.glb' % n, NAN + n)])
        for p in lib.list_assets(NAN + n, True):
            o = lib.load_asset(p)
            if isinstance(o, unreal.StaticMesh): dress(o, table); s = o.get_editor_property('nanite_settings'); put(s, enabled=True, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); o.set_editor_property('nanite_settings', s)
        lib.save_directory(NAN + n, False, True)
    nhap.models(PHOTOS, say, 300)
    for n in PHOTOS:
        for p in lib.list_assets(d.MAU + n, True):
            o = lib.load_asset(p)
            if isinstance(o, unreal.StaticMesh): s = o.get_editor_property('nanite_settings'); put(s, enabled=True, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); o.set_editor_property('nanite_settings', s)
        lib.save_directory(d.MAU + n, False, True)
    say('flowers', len(names), '+', len(PHOTOS))
def flowers():
    """the beds and the single flowers of hoa.json, each kind one body laid many times; what would stand in or on something is left out: a ray from above has to meet the land first"""
    clear('Hoa'); t = time.time(); l = json.load(open(SRC + '/hoa.json')); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); n = gone = 0; sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; none = unreal.DrawDebugTrace.NONE
    for kind, at in sorted(l.items()):
        if kind[0] == '@': meshes = [o for o in map(lib.load_asset, sorted(lib.list_assets(d.MAU + kind[1:], True))) if isinstance(o, unreal.StaticMesh)]
        else: meshes = [body(k) for k in ((kind,) if kind != 'gold' else ('gold_0', 'gold_1'))]
        sets = [[] for _ in meshes]
        for i, (x, y, z, a, s) in enumerate(at):
            p = P(x, y, z); hit = unreal.SystemLibrary.line_trace_single(w, p + V(0, 0, 260), p - V(0, 0, 60), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], none, True); r = hit.to_tuple() if hit else None
            if r and r[0] and (r[4].z > p.z + 14): gone += 1; continue
            sets[i % len(meshes)].append(unreal.Transform(p, unreal.Rotator(0, 0, a), V(s, s, s))); n += 1
        for o, T in zip(meshes, sets):
            if not T or not o: continue
            a = folder(actors.spawn_actor_from_class(unreal.Actor, V()), 'Hoa', kind); h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.InstancedStaticMeshComponent)); c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); c.set_static_mesh(o); c.set_collision_profile_name('NoCollision'); c.set_cast_shadow(kind.startswith(('chuong', 'hong', 'co', 'thach', 'gold', 'anh'))); c.add_instances(T, False, True); c.set_editor_property('instance_end_cull_distance', 9000 if kind.startswith(('nam', 'luu', 'cuc', '@')) else 16000)
    say('flowers', n, 'left out', gone, '%.0f s' % (time.time() - t))
def light(): d.light(); north()
def north():
    """the crow's land has an air of its own: colder, darker, mist lying among the graves and in the gorge; and the place where the Crow Knight waits"""
    clear('PhaBac'); S = lambda c, p, n: folder(actors.spawn_actor_from_class(c, p), 'PhaBac', n); v = S(unreal.PostProcessVolume, P(0, 295, 40), 'KhongKhiPhaBac'); b = v.get_actor_bounds(False)[1]; v.set_actor_scale3d(V(16000 / max(b.x, 1), 13000 / max(b.y, 1), 14000 / max(b.z, 1))); put(v, unbound=False, blend_radius=1800., priority=2.); s = v.settings
    for k, x in dict(auto_exposure_bias=.45, color_saturation=unreal.Vector4(.66, .70, .78, 1), color_gain=unreal.Vector4(.94, .98, 1.06, 1), color_contrast=unreal.Vector4(1.08, 1.08, 1.08, 1), vignette_intensity=.45).items(): put(s, **{'override_' + k: True, k: x})
    put(v, settings=s); w = S(unreal.PostProcessVolume, P(0, 343, 36), 'KhongKhiGiaoDuong'); w.set_actor_scale3d(V(17.5 / 160 * v.get_actor_scale3d().x, 25.5 / 130 * v.get_actor_scale3d().y, 11. / 140 * v.get_actor_scale3d().z)); put(w, unbound=False, blend_radius=120., priority=3.); q = w.settings      # inside the church: candlelight, its colours full
    for k, x in dict(auto_exposure_bias=.25, color_saturation=unreal.Vector4(.92, .92, .94, 1), color_gain=unreal.Vector4(1.03, 1., .96, 1), bloom_intensity=.8).items(): put(q, **{'override_' + k: True, k: x})
    put(w, settings=q); C = getattr(unreal, 'LocalFogVolume', None)
    for x, y, z, r, a in ((2, 187, 15, 26, .55), (-26, 196, 15, 18, .5), (30, 180, 15, 18, .5), (-60, 250, 4, 26, .8), (66, 262, 4, 26, .8), (0, 380, 4, 26, .7), (0, 292, 23, 17, .22)):
        if not C: say('no LocalFogVolume'); break
        f = S(C, P(x, y, z), 'SuongMo'); f.set_actor_scale3d(V(r / 5., r / 5., r / 11.)); c = f.get_component_by_class(unreal.LocalFogVolumeComponent); put(c, radial_fog_extinction=a, height_fog_extinction=a, height_fog_falloff=600., fog_albedo=unreal.LinearColor(.62, .68, .76, 1))
    t = S(unreal.TargetPoint, P(0, 300, 24.7), 'Boss_CrowKnight'); t.tags = list(t.tags) + ['Boss', 'CrowKnight']; say('north')
def village():
    """Oakheart as the chair built it: its own code makes its stuffs and brings its meshes, only the places are moved (lang.json)"""
    import importlib; sys.path.insert(0, HERE + '/lang') if HERE + '/lang' not in sys.path else None; import dung_lang as L; importlib.reload(L); L.M = json.load(open(HERE + '/lang/Nguon/lang.json')); L.ROOT = HOME + '/Oakheart'; L.say = say; L.LINE = '-LangGiu'; t = time.time(); m = L.M
    if hasattr(L.D, 'ROOT'): L.D.ROOT = L.ROOT
    clear('Lang'); n = len(m['meshes']); had = lambda k, fn: lib.load_asset(L.ROOT + '/Mat/L_' + k) if lib.does_asset_exist(L.ROOT + '/Mat/L_' + k) else fn(); mats = {k: had(k, lambda: L.material(k)) for k in [*L.KIND, *L.LEAFY, *L.MORE]}; mats['smoke'] = had('smoke', L.smoke_stuff); lib.save_directory(L.ROOT + '/Mat', False, True); say('its stuffs %.0f s' % (time.time() - t)); L.bring_new(n, mats); before = set(a.get_path_name() for a in actors.get_all_level_actors()); mesh = [next((q for q in (lib.load_asset(p) for p in lib.list_assets(L.ROOT + '/Lang/' + q['name'], True)) if isinstance(q, unreal.StaticMesh)), None) for q in m['meshes']]; names = [q['name'] for q in m['meshes']]
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); fn = unreal.SubobjectDataBlueprintFunctionLibrary; count = 0; new = chat.by_house()
    for k, o in enumerate(mesh):      # the photographed stuffs in place of the drawn ones; a dark hole in a house wall becomes a window
        if o is None: continue
        for j, q in enumerate(o.static_materials):
            q = str(q.material_slot_name); q = next((e for e in sorted([*new, 'dark'], key=len, reverse=True) if e in q.lower()), None)
            if q == 'dark': names[k].startswith('house') and o.set_material(j, mat('M_CuaSo'))
            elif q: o.set_material(j, mat(new[q]))
    birch, slots, turf = GROWN('Birch'), {}, []; [turf.append(o) for g in ('grass_medium_01', 'grass_medium_02') for q in lib.list_assets(d.MAU + g, True) for o in [lib.load_asset(q)] if isinstance(o, unreal.StaticMesh)]
    def ours(name, o):      # the forest's own bushes, leaves and grass for the chair's drawn ones, as tall or as wide
        j = int(name[-1]) if name[-1].isdigit() else 0; q = body('fallen_%d' % (j % 3)) if name.startswith('leaves_') else body('rust_%d' % (j % 3)) if name.startswith('shrub_') else turf[j * 3 % len(turf)] if name.startswith('tuft_') and turf else body('chay_%d' % (j % 4)) if name.startswith('burnt_') else body('goc_chay_0') if name == 'stump' else body('than_chay_0') if name == 'log' else None
        if not q: return None
        a, b = o.get_bounding_box(), q.get_bounding_box(); return q, ((a.max.x - a.min.x) / (b.max.x - b.min.x) if name.startswith(('leaves_', 'log')) else (a.max.z - a.min.z) / max(b.max.z - b.min.z, 1.)) * (1.15 if name.startswith('tuft_') else 1.)
    for p in m['places']:
        i, at = p['mesh'], p['at']; name = names[i]
        if name.startswith(('autumn_', 'birch_', 'spruce_')) and mesh[i] and birch:
            for j, e in enumerate(at):
                q = L.D.place(e); w = q.translation; h = (mesh[i].get_bounding_box().max.z) * q.scale3d.z; r = (j * 37 + i * 11) % 100 / 100.
                if name.startswith('spruce_'): o = fir('cbc'[j % 3]); b = o.get_bounding_box(); s = h / (b.max.z - b.min.z); c = (b.max + b.min) * .5; spawn(o, w - V(c.x * s, c.y * s, 8), 0, s, 'Lang', 'fir')
                else: o = birch[(j + i) % len(birch)]; a = spawn(o, w - V(0, 0, 8), r * 360, h / tall(o), 'Lang', 'gold'); clothe(a, o, 'gold', r, slots)
                count += 1
            continue
        if mesh[i] is None: say('no mesh', name); continue
        if name.startswith(('gate', 'stairs', 'well', 'stall')): put(mesh[i].get_editor_property('body_setup'), collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)      # one walks through a gate, not against its box
        if len(at) == 1: q = L.D.place(at[0]); a = actors.spawn_actor_from_object(mesh[i], q.translation); a.set_actor_transform(q, False, False); a.set_actor_label(name); count += 1; name.startswith(('falling', 'smoke')) and quiet(a); [window(q.transform_location(L.U3(e[:3])), q.transform_location(L.U3([e[0] + e[3], e[1], e[2] + e[4]])), e[5], e[6], 'Lang') for e in m.get('panes', {}).get(name, [])]; continue
        a = actors.spawn_actor_from_class(unreal.Actor, V()); a.set_actor_label(name); h = sub.k2_gather_subobject_data_for_instance(a); new, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0], new_class=unreal.InstancedStaticMeshComponent)); c = fn.get_object(sub.k2_find_subobject_data_from_handle(new)); new = ours(name, mesh[i]) if len(at) > 1 else None; T = [L.D.place(q) for q in at]; c.set_static_mesh(new[0] if new else mesh[i]); c.add_instances([unreal.Transform(q.translation, q.rotation.rotator(), q.scale3d * new[1]) for q in T] if new else T, False, True); count += len(at)
        if name.startswith(('tuft', 'leaves')): c.set_cast_shadow(False)
        if name.startswith(('tuft', 'leaves', 'falling', 'autumn', 'birch', 'spruce', 'shrub', 'embers')): c.set_collision_profile_name('NoCollision')
    say('its places', count, '%.0f s' % (time.time() - t))
    for l, power, wide in [(q, 14, 9) for q in m['lamps']] + [(q, 30, 8) for q in m['hearth']]: point(L.U3(l), power, wide * 100., 'Lang')
    burn(dict(burns=[[v.x / 100, -v.y / 100, v.z / 100 - .25, 3, .55, False] for v in map(L.U3, m['hearth'])]), 'Lang')
    try: L.move(mesh, L.bring_people(mats))
    except Exception: say(traceback.format_exc())
    for q in m['smoke']: a = actors.spawn_actor_from_object(mesh[names.index('smoke_strong' if q[3] > .7 else 'smoke_thin')], L.U3(q)); a.set_actor_label('smoke'); c = quiet(a); c.set_editor_property('bounds_scale', 60.)
    [folder(a, 'Lang') for a in actors.get_all_level_actors() if a.get_path_name() not in before]; lib.save_directory(L.ROOT, False, True); say('village %.0f s' % (time.time() - t))
E = lambda *p: P(*p)
def cameras():      # [name, eye, looks at, field of view]
    return [('toan_canh', E(0, -430, 270), E(4, -50, -10), 52), ('toan_canh_2', E(330, -120, 190), E(20, -20, 0), 52), ('vinh_bien', E(92, -14, 14), E(130, 14, -5), 62), ('bai_cat', E(108, 34, 5), E(131, 8, -5), 62), ('cong_da', E(118, 6, -2.2), E(136, 21, -1.5), 60), ('ran_san_ho', E(121.5, 2, 1), E(131, -1, -5.5), 50),
        ('ho_guong', E(-8, 60, 20), E(-27, 106, 10), 58), ('soi_co_thu', E(82, 66, 19), E(105, 90, 17), 62), ('ho_ngap', E(72, -88, 7), E(100, -68, -3), 62), ('nha_ho', E(96.5, -81.5, .6), E(100.5, -70, -2.4), 62), ('trai_go', E(24, -108, 14), E(39, -132, 5), 62), ('ho_rong', E(-36, -103, 14), E(-50, -124, 5), 62), ('vong_da', E(-80, -72, 16), E(-101, -89, 8), 62), ('thap_canh', E(-102, 42, 16), E(-124, 60, 17), 62), ('gian_duong', E(-112, 8, 12), E(-130, 25, 10), 62), ('nam_den', E(-73.2, 88.5, 10.5), E(-86, 100, 8.6), 62),
        ('khe_nui', E(4.5, -109, 5.2), E(-9, -130, 2), 66), ('cong_lang', E(-12, -141, 4.2), E(-7.6, -163, 1.6), 58), ('lang', E(-8, -312, 62), E(-2, -212, 0), 52), ('ben_thuyen', E(112, -300, 17), E(66, -256, -3), 56), ('ben_thuyen_2', E(52, -243, 5.5), E(78, -266, -3), 64), ('cau_go', E(67.5, -33.5, 8.6), E(64.8, -19, 5.2), 64), ('vach_tay', E(-196, -150, 20), E(-140, -60, 4), 60), ('vach_bac_dong', E(182, 130, 24), E(120, 100, 4), 60), ('vach_lang', E(-128, -250, 12), E(-76, -205, -1), 60), ('duong_hai_dang', E(56, -279, 1.4), E(90, -290, -2), 62), ('hai_dang', E(70, -320, 8), E(90, -286, -1), 60),
        ('phao_dai', E(0, 150, 62), E(0, 300, 24), 60), ('phao_dai_2', E(-150, 190, 78), E(4, 300, 20), 56), ('phao_dai_3', E(130, 210, 58), E(0, 305, 22), 58), ('nghia_trang', E(4, 162, 19.5), E(0, 200, 16), 66), ('nghia_trang_2', E(-30, 172, 26), E(8, 196, 14), 62), ('san_boss', E(0, 277, 27), E(0, 312, 32), 72),
        ('trong_giao_duong', E(0, 321.5, 27.6), E(0, 358, 31), 84), ('trong_ngai', E(0, 350.5, 27.6), E(0, 361, 29.6), 66), ('trong_nguoc', E(1.2, 358, 28.6), E(0, 319, 34), 80), ('trong_hanh_lang', E(-7.2, 326.4, 27.4), E(-8.2, 353, 28.8), 78), ('trong_vom', E(0, 340, 27.2), E(0, 348.5, 45), 92), ('trong_mo_vua', E(4., 347.7, 27.5), E(18, 347.7, 31), 82), ('duong_ho_guong', E(-62, 111, 12), E(-49, 119.5, 12), 70)]
def go(tell, *names):
    global say; say = d.say = tell
    for n in names: t = time.time(); (bodies(n[1:]) if isinstance(n, tuple) else globals()[n]()); say('   %s %.1f s' % (n, time.time() - t))
    levels.save_current_level()
