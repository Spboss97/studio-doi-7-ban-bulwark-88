"""The forest map put together inside Unreal, layer by layer: stuff(), bodies(), begin(), ground(), water(), places(), trees(), scatter(), light(). go(say, names...) does the named ones in turn and saves. Level: /Game/Rung/AmberFord.
Engine parts used: Landscape, Water, PCG (undergrowth), Procedural Vegetation Editor (trees, cay.py), Nanite, Lumen."""
import json, math, os, sys, time
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/Nguon'; sys.path.append(HERE + '/py')
import chat, nhap
lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector; LEVEL = '/Game/Rung/AmberFord'; NAN = '/Game/Rung/Nan/'; MAU = '/Game/Rung/Mau/'; say = print
M = lambda: json.load(open(SRC + '/rung.json'))
P = lambda x, y, z=0.: V(x * 100, -y * 100, z * 100)      # my metres -> Unreal
def put(o, **k): [o.set_editor_property(a, b) for a, b in k.items()]; return o
def folder(a, name, label=None): a.set_folder_path('Rung/' + name); a.tags = list(a.tags) + ['rung_' + name]; label and a.set_actor_label(label); return a
def clear(name):
    l = [a for a in actors.get_all_level_actors() if ('rung_' + name) in [str(t) for t in a.tags]]; l and actors.destroy_actors(l)
def spawn(o, p, yaw=0., size=1., name='Vat', label=None, pitch=0., roll=0.):
    a = actors.spawn_actor_from_object(o, p, unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)); a.set_actor_scale3d(V(size, size, size) if not isinstance(size, tuple) else V(*size)); return folder(a, name, label)
def mesh_of(p):
    n, m = p.split('/'); d = MAU + '%s/%s/StaticMeshes/' % (n, n); return lib.load_asset(d + (m if lib.does_asset_exist(d + m) else m + '_LOD0'))
def centre():
    """the makers lay the pieces of a set side by side, so most stand metres away from their own origin; laid on a slope they came to hang in the air or sink. Every piece is brought over its own origin (once: a second run finds nothing)"""
    A, T = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshTransforms; k = 0
    for q in lib.list_assets(MAU, True):
        o = lib.load_asset(q)
        if not isinstance(o, unreal.StaticMesh) or 'lantern' in o.get_name(): continue
        b = o.get_bounding_box(); x, y = (b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2; r = max(b.max.x - b.min.x, b.max.y - b.min.y) / 2
        if math.hypot(x, y) < max(2., .12 * r): continue
        m = unreal.DynamicMesh(); A.copy_mesh_from_static_mesh(o, m, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); T.translate_mesh(m, V(-x, -y, 0)); c = unreal.GeometryScriptCopyMeshToAssetOptions(); put(c, enable_recompute_normals=False, enable_recompute_tangents=False, enable_remove_degenerates=False, replace_materials=False, emit_transaction=False); A.copy_mesh_to_static_mesh(m, o, c, unreal.GeometryScriptMeshWriteLOD()); k += 1
    lib.save_directory(MAU, False, True); say('brought over their own origin', k)
def dress(o, table):      # materials by the name of the slot
    l = list(o.static_materials); new = False
    for s in l:
        n = str(s.material_slot_name)
        if n in table and s.material_interface != table[n]: s.set_editor_property('material_interface', table[n]); new = True
    if new: o.set_editor_property('static_materials', l)      # all at once: every single set_material builds the whole body again

def stuff():
    chat.all_(); chat.ground(); chat.stream(True); plants()
def plants():
    T = lambda n: MAU + '%s/%s/Textures/%s' % (n, n, n)
    pic = lambda n: next(p.split('.')[0] for p in lib.list_assets(MAU + n + '/' + n + '/Textures') if '_diff' in p and 'glass' not in p)
    for name, n, tint, grey, lum in (('M_CoKho', 'grass_medium_01', (1.0, .86, .50, 1), .22, 2.3), ('M_CoXanh', 'grass_medium_02', (.90, .92, .58, 1), .15, 1.9), ('M_DuongXi', 'fern_02', (1.12, .86, .46, 1), .18, .9), ('M_CoDai', 'weed_plant_02', (.84, .90, .62, 1), .12, 1.35), ('M_BuiVang', 'celandine_01', (.96, .94, .60, 1), .12, .95)):
        chat.card(name, (pic(n), T(n) + '_nor_gl', None), tint, grey, 0, lum, .35, .7, .66, .2); m = lib.load_asset(chat.HOME + '/' + name)
        for p in lib.list_assets(MAU + n, True):
            o = lib.load_asset(p)
            if isinstance(o, unreal.StaticMesh): o.set_material(0, m); s = o.get_editor_property('nanite_settings'); put(s, enabled=True, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); o.set_editor_property('nanite_settings', s)
    crowns(); lib.save_directory(chat.HOME, False, True); say('stuff')
def pics(n):      # colour and bumps of a photographed model
    l = lib.list_assets(MAU + n, True); g = lambda *k: next(p.split('.')[0] for p in l if '/Textures/' in p and any(q in p for q in k)); return g('_diff'), g('_nor'), None
SCAN = {'stone_01': (.7, (1.25, 1.12, .95, 1), .3), 'rock_07': (.7, (1.35, 1.2, 1., 1), .3), 'rock_09': (.7, (1.3, 1.16, .98, 1), .3), 'rock_moss_set_01': (.4, (1.12, 1.04, .92, 1), .5), 'rock_moss_set_02': (.4, (1.15, 1.06, .93, 1), .45), 'boulder_01': (.6, (1.05, .98, .87, 1), .55), 'rock_face_01': (.6, (.8, .79, .75, 1), .55), 'rock_face_02': (.6, (.8, .79, .75, 1), .55), 'namaqualand_cliff_02': (.72, (.78, .78, .75, 1), .6), 'mountainside': (.6, (.85, .84, .8, 1), .55), 'dead_tree_trunk_02': (.45, (.8, .68, .55, 1), .35), 'dead_tree_trunk': (.45, (.8, .68, .55, 1), .35)}
def scans():
    for n, (grey, tint, moss) in SCAN.items():
        m = chat.scan('M_Q_' + n, pics(n), grey, tint, moss)
        for p in lib.list_assets(MAU + n, True):
            o = lib.load_asset(p)
            if isinstance(o, unreal.StaticMesh): o.set_material(0, m); put(o.get_editor_property('body_setup'), collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    lib.save_directory(MAU, False, True); lib.save_directory(chat.HOME, False, True); say('scans')
def mats():      # the stuffs whose code changes most, without the photographed plants
    chat.all_(); chat.ground(); chat.stream(True); chat.flame(); lib.save_directory(chat.HOME, False, True)
def leaf_out():      # the engine's own leaf picture -> La/goc_C.tga, for la.py
    t = unreal.AssetExportTask(); put(t, object=lib.load_asset('/ProceduralVegetationEditor/SampleAssets/StarterContent/' + find('T_LeafTree_01_Foliage') + '_CA'), filename=HERE + '/La/goc_C.tga', automated=True, prompt=False, replace_identical=True); os.makedirs(HERE + '/La', exist_ok=True); say('leaf picture', unreal.Exporter.run_asset_export_task(t))
def leaf_in():      # what la.py made
    nhap.bring([(HERE + '/La/%s.png' % n, '/Game/Rung/La') for n in ('T_LaRoi_C', 'T_LaRoi_N', 'T_LaCay_C', 'T_LaCay_N')])
    for n in ('T_LaRoi_N', 'T_LaCay_N'): put(lib.load_asset('/Game/Rung/La/' + n), srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP)
    for n in ('T_LaRoi_C', 'T_LaCay_C'): put(lib.load_asset('/Game/Rung/La/' + n), scale_mips_for_alpha_coverage=True, alpha_coverage_thresholds=unreal.Vector4(0, 0, 0, .33)) if hasattr(unreal.Texture, 'scale_mips_for_alpha_coverage') else None
    lib.save_directory('/Game/Rung/La', False, True); say('leaves in', len(lib.list_assets('/Game/Rung/La')))
def crowns():      # the leaves and barks of the grown trees: photographs with their own colours
    R = '/ProceduralVegetationEditor/SampleAssets/StarterContent/'; T = ('/Game/Rung/La/T_LaCay_C', '/Game/Rung/La/T_LaCay_N', None); C = R + find('T_Conifer_Foliage_01'); C = (C + '_CA', C + '_NT', None)
    chat.card('M_LaVang', T, (.94, .90, .82, 1), 0, 0, .74, .6, .85, .58, .5); chat.card('M_LaCam', T, (1.0, .56, .40, 1), .08, 0, .74, .6, .85, .58, .6); chat.card('M_LaXanh', T, (.52, .80, .40, 1), .10, 0, .62, .5, .85, .58, .35)      # gold, fire, late green
    chat.card('M_ThongXanh', C, (.95, .96, .92, 1), .10, 0, 1.05, .45, .5, .6, .15); chat.card('M_ThongGi', C, (1.35, .92, .60, 1), .20, 0, 1.05, .45, .5, .6, .3); chat.loose('M_LaThat'); chat.loose('M_LaThatSang', .5); chat.loose('M_LaBui', 0., 5.)
    chat.wood('M_VoBach', 'japanese_sycamore', (.62, .60, .56, 1), .05, scale=.7, grey=.15, bite=1.2); chat.wood('M_VoThong', 'pine_bark', (.80, .78, .76, 1), .08, scale=.8, grey=.15, bite=1.5)
def find(n):
    for p in lib.list_assets('/ProceduralVegetationEditor/SampleAssets', True):
        if p.split('.')[-1] == n + '_CA': return p.split('.')[0][:-3].replace('/ProceduralVegetationEditor/SampleAssets/StarterContent/', '')
    raise Exception(n)
def bodies(only=None):
    m = M(); table = {k: lib.load_asset(chat.HOME + '/' + v) for k, v in dict(bark='M_VoSoi', timber='M_Coc', plank='M_Van', cut='M_Cat', rope='M_Thung', iron='M_Sat', glow='M_Den', rock='M_Da', block='M_DaXay', leaf='M_La', shine='M_LaSang', stream='M_Suoi', litter='M_LaThat', leafage='M_LaBui', redleaf='M_LaThatSang').items()}
    l = [n for n in m['meshes'] if not only or any(n.startswith(o) for o in only)]; nhap.bring([(SRC + '/%s.glb' % n, NAN + n) for n in l]); k = 0
    for n in l:
        for p in lib.list_assets(NAN + n, True):
            o = lib.load_asset(p)
            if not isinstance(o, unreal.StaticMesh): continue
            dress(o, table); s = o.get_editor_property('nanite_settings'); put(s, enabled=n != 'stream'); n.startswith(('fallen', 'rust', 'ember')) and put(s, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA); o.set_editor_property('nanite_settings', s); k += 1
            if n in ('bridge', 'ruin', 'gate', 'palisade_a', 'palisade_b', 'cliff_a', 'cliff_b') or n.startswith(('oak_', 'rock_', 'trunk_')): put(o.get_editor_property('body_setup'), collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    lib.save_directory(NAN, False, True); say('bodies', k, [str(q.material_slot_name) for q in body('ruin').static_materials])
def body(n):
    for p in lib.list_assets(NAN + n, True):
        o = lib.load_asset(p)
        if isinstance(o, unreal.StaticMesh): return o
    raise Exception('no body ' + n)
def begin():
    if lib.does_asset_exist(LEVEL): levels.load_level(LEVEL)
    else: levels.new_level(LEVEL)
    say('level')
def floats(f): import array; a = array.array('f'); a.frombytes(open(SRC + '/' + f, 'rb').read()); return a.tolist()
def ground():
    clear('Dat'); m = M(); L = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem); n = m['n']; H = m['half'] * 100; comp = (n - 1) // 63; q = 2 * H / (n - 1); zs = 10.
    land = L.create_landscape(V(0, 0, 0), unreal.Rotator(), V(q, q, zs), unreal.IntPoint(comp, comp), 1, 63, None); folder(land, 'Dat', 'Dat'); r = L.get_landscape_resolution(land); say('landscape', r.x, r.y, [str(e) for e in (land.get_edit_layers() if hasattr(land, 'get_edit_layers') else [])][:3])
    e = land.get_edit_layers()[0] if land.get_edit_layers() else None; name = e.get_name() if hasattr(e, 'get_name') else str(e)
    for c in ('get_layer_name',): name = str(getattr(e, c)()) if hasattr(e, c) else name
    h = floats('cao.f32'); say('layer', name, 'was', L.get_heightmap_data(land, name)[:3]); L.set_heightmap_data(land, name, [v * 100. for v in h]); back = L.get_heightmap_data(land, name); say('height', h[5000] * 100, back[5000], h[500000] * 100, back[500000])
    for k in ('Path', 'Gravel', 'Moss', 'Leaf', 'Earth'):
        i = '/Game/Rung/Lop/%s_LayerInfo' % k; f = lib.load_asset(i) if lib.does_asset_exist(i) else L.create_target_layer_info(k, '/Game/Rung/Lop'); land.add_target_layer(k, f); L.set_weightmap_data(land, name, k, floats('lop_%s.f32' % k))
    land.set_editor_property('landscape_material', lib.load_asset(chat.HOME + '/M_Dat')); say('weights', L.get_weightmap_data(land, name, 'Leaf')[500000:500003]); lib.save_directory('/Game/Rung/Lop', False, True)
def water():
    clear('Nuoc'); m = M(); a = spawn(body('stream'), V(0, 0, 0), name='Nuoc', label='Suoi'); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a = spawn(lib.load_asset('/Engine/BasicShapes/Plane'), P(33, -8, m['level'] - .012), size=(40, 27, 1), name='Nuoc', label='Ho'); a.static_mesh_component.set_material(0, lib.load_asset(chat.HOME + '/M_Ho')); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.static_mesh_component.set_cast_shadow(False); say('water')
SWAP = {'rock_0': ('boulder_01/boulder_01', 1, 0, 2.2, -.25), 'rock_1': ('boulder_01/boulder_01', 1, 0, 1.5, -.2), 'rock_2': ('boulder_01/boulder_01', 1, 0, 1.12, -.15), 'rock_3': ('rock_moss_set_02_rock%02d', 7, 7, .85, -.15), 'rock_4': ('rock_moss_set_02_rock%02d', 7, 7, .6, -.12), 'rock_5': ('rock_moss_set_02_rock%02d', 7, 7, .42, -.05), 'trunk_2': ('dead_tree_trunk_02/dead_tree_trunk_02', 1, 0, 1.05, .1)}      # sculpted -> photographed: name, how many, from, size, how deep
def places():
    clear('Vat'); m = M(); made = {n: body(n) for n in m['meshes']}; n = 0
    for p in m['places']:
        k = p['mesh']
        if k == 'stream': continue
        o = made[k]
        if k == 'lantern': continue
        if k in SWAP: q = SWAP[k]; g = '%s/%s' % (q[0].split('_rock')[0], q[0]) if '_rock' in q[0] else q[0]; i = n % q[1]; o = mesh_of(g % (i + q[2]) if '%' in g else g); p = dict(p, size=p['size'] * q[3], z=p['z'] + q[4])
        a = spawn(o, P(p['x'], p['y'], p['z']), -p['yaw'], p['size'], label=k); n += 1
        if k.startswith(('gold', 'ember', 'blue', 'reed', 'fallen', 'rust')): a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for x, y, z in m['lamps']:
        for q in ('wooden_lantern_01', 'wooden_lantern_01_door', 'wooden_lantern_01_handle'):
            f = spawn(mesh_of('wooden_lantern_01/' + q), P(x, y, z - .2), 20, 1.25, label='Den').static_mesh_component; f.set_cast_shadow(False)
            if not q.endswith('handle'): f.set_material(1, lib.load_asset(chat.HOME + '/M_Lua'))      # its panes glow
        a = folder(actors.spawn_actor_from_class(unreal.PointLight, P(x, y, z + .02)), 'Vat', 'DenSang'); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); put(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=24., attenuation_radius=1100., use_temperature=True, temperature=2150., source_radius=6., soft_source_radius=12., volumetric_scattering_intensity=2.5)
    say('places', n)
def trees():
    clear('Cay'); m = M(); S = '/ProceduralVegetationEditor/SampleAssets/StarterContent/'; mat = lambda n: lib.load_asset(chat.HOME + '/' + n); n = 0
    grown = lambda k: [lib.load_asset('/Game/Rung/Cay/SM_%s_%d' % (k, i)) for i in range(4) if lib.does_asset_exist('/Game/Rung/Cay/SM_%s_%d' % (k, i))]
    birch = grown('Birch') or [lib.load_asset(S + 'DeciduousTree_01/PVE_Deciduous_Tree_01')]; fir = grown('Fir') or [lib.load_asset(S + 'ConiferTree_01/PVE_Conifer_01')]; snag = [body('snag_%d' % i) for i in range(3)]; say('trees out of', [o.get_name() for o in birch + fir])
    for t in m['trees']:
        k = t['kind']; o = {'gold': birch, 'fir': fir, 'snag': snag}[k]; o = o[t['n'] % len(o)]; s = t['size'] * {'gold': .72, 'fir': .44, 'snag': 1.}[k]; a = spawn(o, P(t['x'], t['y'], t['z']), t['yaw'], s, 'Cay', k); n += 1; c = a.get_component_by_class(unreal.MeshComponent)
        if k == 'snag': continue
        for i, q in enumerate(c.get_material_slot_names()):
            q = str(q); leafy = 'Foliage' in q; c.set_material(i, mat((('M_LaCam' if t['hue'] > .72 else 'M_LaVang') if k == 'gold' else ('M_ThongXanh' if t['hue'] > .8 else 'M_ThongGi')) if leafy else ('M_VoBach' if k == 'gold' else 'M_VoThong')))
    say('trees', n)
H = unreal.PCGAttributePropertySelectorBlueprintHelpers
def graph(where='/Game/Rung', dry_=-66., low=-125.):
    """the undergrowth as one PCG graph: the landscape is sampled, points are kept where the painted layer says so, meshes are laid by weight"""
    path = where + '/PCG_DuoiTan'; lib.does_asset_exist(path) and lib.delete_asset(path); g = unreal.AssetToolsHelpers.get_asset_tools().create_asset('PCG_DuoiTan', where, unreal.PCGGraph, unreal.PCGGraphFactory())
    src, s = g.add_node_of_type(unreal.PCGGetLandscapeSettings); put(s, unbounded=False); s.sampling_properties = put(s.sampling_properties, get_layer_weights=True); src.set_node_position(-1600, 0) if hasattr(src, 'set_node_position') else None; y = [0]
    def lay(per, layer, low, high, meshes, size, offset=(0, 0), lean=4., near=None, z=None, more=(), upright=False, shade=False):
        a, s = g.add_node_of_type(unreal.PCGSurfaceSamplerSettings); put(s, points_per_squared_meter=per, looseness=1., point_extents=V(12, 12, 12), seed=y[0] * 31 + 5, unbounded=False, apply_density_to_points=False); g.add_edge(src, 'Out', a, 'Surface'); pin = 'Out'
        for name, lo, hi in ((layer, low, high),) + tuple(more) + ((('Sand', -1, .35),) if where != '/Game/Rung' else ()):      # nothing grows or lies on bare rock
            f, s = g.add_node_of_type(unreal.PCGAttributeFilteringRangeSettings); t = s.target_attribute; t.import_text('PCGBegin(%s)PCGEnd' % ('$Position.Z' if name == 'Z' else name)); s.set_editor_property('target_attribute', t); assert '$Density' not in s.target_attribute.export_text()
            for w, v in (('min_threshold', lo), ('max_threshold', hi)): q = s.get_editor_property(w); c = q.attribute_types; put(c, type=unreal.PCGMetadataTypes.DOUBLE if name == 'Z' else unreal.PCGMetadataTypes.FLOAT, double_value=float(v), float_value=float(v)); put(q, use_constant_threshold=True, attribute_types=c, inclusive=True); s.set_editor_property(w, q)
            put(s, warn_on_data_missing_attribute=False); g.add_edge(a, pin, f, 'In'); a, pin = f, 'InsideFilter'
        t, s = g.add_node_of_type(unreal.PCGTransformPointsSettings); put(s, rotation_min=unreal.Rotator(roll=-lean, pitch=-lean, yaw=0), rotation_max=unreal.Rotator(roll=lean, pitch=lean, yaw=360), scale_min=V(size[0], size[0], size[0]), scale_max=V(size[1], size[1], size[1]), uniform_scale=True, offset_min=V(0, 0, offset[0]), offset_max=V(0, 0, offset[1]), absolute_rotation=upright, seed=y[0] * 7 + 1); g.add_edge(a, pin, t, 'In')
        e, s = g.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); s.set_mesh_selector_type(unreal.PCGMeshSelectorWeighted); sel = s.mesh_selector_parameters; l = []
        for o, w in meshes: q = unreal.PCGMeshSelectorWeightedEntry(); d = q.get_editor_property('descriptor'); put(d, static_mesh=o, cast_shadow=shade); q.set_editor_property('descriptor', d); q.set_editor_property('weight', w); l.append(q)
        sel.set_editor_property('mesh_entries', l); g.add_edge(t, 'Out', e, 'In'); y[0] += 1
    X = lambda *l: [(mesh_of(q), w) for q, w in l]; B = lambda *l: [(body(q), w) for q, w in l]; off = ('Path', -1, .12); dry = ('Z', dry_, 9e9); g1 = 'grass_medium_01/grass_medium_01_'; g2 = 'grass_medium_02/grass_medium_02_'
    lay(3., 'Moss', .30, 2, X((g2 + 'c', 3), (g2 + 'd', 3), (g2 + 'e', 2), (g2 + 'b', 2), (g1 + 'tall_a', 3), (g1 + 'tall_b', 3)), (.7, 1.5), (-2, 0), more=(off, dry))
    lay(1.8, 'Leaf', .2, 2, X((g1 + 'large_a', 2), (g1 + 'large_b', 2), (g1 + 'mid_a', 2), (g1 + 'tall_c', 3), (g1 + 'tall_a', 3)), (.7, 1.5), (-2, 0), more=(off, dry))
    lay(1.1, 'Leaf', .2, 2, B(('fallen_0', 1), ('fallen_1', 1), ('fallen_2', 1)), (.7, 1.25), (0, 1), more=(('Path', -1, .4), dry)); lay(.06, 'Path', .5, 2, B(('fallen_0', 1), ('fallen_1', 1)), (.5, .9), (0, 1)); lay(.3, 'Earth', .3, 2, B(('fallen_0', 1), ('fallen_2', 1)), (.6, 1.1), (0, 1), more=(dry,))
    lay(.12, 'Moss', .3, 2, X(('fern_02/fern_02_a', 2), ('fern_02/fern_02_b', 2), ('fern_02/fern_02_c', 2), ('fern_02/fern_02_d', 1)), (.7, 1.3), (-3, 0), more=(off, dry), shade=True); lay(.05, 'Leaf', .3, 2, X(('fern_02/fern_02_b', 1), ('fern_02/fern_02_c', 1), ('weed_plant_02/weed_plant_02_a', 2), ('celandine_01/celandine_01_a', 1)), (.7, 1.3), (-3, 0), more=(off, dry), shade=True)
    lay(.2, 'Leaf', .2, 2, B(('rust_0', 2), ('rust_1', 2), ('rust_2', 2), ('scrub_0', 1), ('scrub_1', 1)), (.5, 1.1), (-3, 0), more=(off, dry), shade=True); lay(.1, 'Earth', .3, 2, B(('rust_0', 1), ('rust_1', 1), ('scrub_0', 1), ('scrub_2', 1)), (.4, .9), (-3, 0), more=(off, dry), shade=True)
    twig = X(('dry_branches_medium_01/dry_branches_medium_01_a', 2), ('dry_branches_medium_01/dry_branches_medium_01_b', 3), ('dry_branches_medium_01/dry_branches_medium_01_c', 3), ('bark_debris_01/bark_debris_01_a', 1), ('bark_debris_01/bark_debris_01_c', 1), ('single_root/single_root', 1), ('shrub_01/shrub_01', 1)); lay(.24, 'Leaf', .15, 2, twig, (.7, 1.5), (-3, 0), more=(off, dry)); lay(.2, 'Earth', .3, 2, twig, (.7, 1.5), (-3, 0), more=(off, dry))
    pebble = X(('stone_01/stone_01', 3), ('rock_07/rock_07', 2), ('rock_09/rock_09', 2)); lay(.5, 'Earth', .25, 2, pebble, (.5, 1.4), (-4, -1.5), 14, more=(off,)); lay(.2, 'Leaf', .2, 2, pebble, (.5, 1.3), (-4, -1.5), 14, more=(off, dry)); lay(5., 'Gravel', .3, 2, pebble, (.7, 2.2), (-5, -2), 16, more=(('Z', low, 9e9),))
    set2 = X(*[('rock_moss_set_02/rock_moss_set_02_rock%02d' % i, 1) for i in (7, 8, 9, 10, 12)]); lay(.42, 'Gravel', .4, 2, set2, (.15, .5), (-11, -5), 10, more=(('Z', low, 9e9),)); lay(.035, 'Leaf', .2, 2, set2, (.2, .55), (-14, -7), 8, more=(off, dry), shade=True); lay(.035, 'Earth', .3, 2, set2, (.2, .5), (-14, -7), 8, more=(off, dry), shade=True)
    lib.save_asset(path); return g
def scatter():
    clear('DuoiTan'); g = graph(); a = folder(actors.spawn_actor_from_class(unreal.PCGVolume, V(0, 0, 200)), 'DuoiTan', 'DuoiTan'); b = a.get_actor_bounds(False)[1]; q = a.get_actor_scale3d(); a.set_actor_scale3d(V(q.x * 6200 / b.x, q.y * 6200 / b.y, q.z * 2500 / b.z)); c = a.get_component_by_class(unreal.PCGComponent); c.set_graph(g); c.call_method('GenerateLocal', (True,)); say('scatter', b)
def light():
    clear('Anh'); S = lambda c, p=V(0, 0, 0), r=unreal.Rotator(), n=None: folder(actors.spawn_actor_from_class(c, p, r), 'Anh', n)
    a = S(unreal.DirectionalLight, V(0, 0, 3000), unreal.MathLibrary.make_rot_from_x(V(-.46, .64, -.66)), 'MatTroi'); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(5.); put(c, atmosphere_sun_light=True, forward_shading_priority=1, use_temperature=True, temperature=5000., light_source_angle=6., volumetric_scattering_intensity=1.5)
    a = S(unreal.DirectionalLight, V(0, 0, 3000), unreal.MathLibrary.make_rot_from_x(V(.25, -.35, -1)), 'SangNen'); q = a.light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE); q.set_intensity(1.3); q.set_cast_shadow(False) if hasattr(q, 'set_cast_shadow') else q.set_editor_property('cast_shadows', False); put(q, atmosphere_sun_light=False, use_temperature=True, temperature=6200., volumetric_scattering_intensity=0., specular_scale=0.)      # light from everywhere, no shadows: the dark stays readable
    S(unreal.SkyAtmosphere, n='KhiQuyen'); a = S(unreal.SkyLight, V(0, 0, 1000), n='AnhTroi'); a.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); put(a.light_component, real_time_capture=True, light_color=unreal.Color(r=255, g=236, b=214)); a.light_component.set_intensity(15.)
    f = S(unreal.ExponentialHeightFog, V(0, 0, 0), n='Suong').component; put(f, fog_density=.024, fog_height_falloff=.35, enable_volumetric_fog=True, volumetric_fog_scattering_distribution=.55, volumetric_fog_extinction_scale=1.2, volumetric_fog_distance=9000., fog_inscattering_luminance=unreal.LinearColor(.05, .042, .034, 1))
    v = S(unreal.PostProcessVolume, n='MauPhim'); put(v, unbound=True); s = v.settings
    for k, x in dict(auto_exposure_min_brightness=1., auto_exposure_max_brightness=1., auto_exposure_bias=.7, color_saturation=unreal.Vector4(.86, .86, .86, 1), color_contrast=unreal.Vector4(1.02, 1.02, 1.02, 1), bloom_intensity=.6, vignette_intensity=.3, ambient_occlusion_intensity=.7, ambient_occlusion_radius=120., lumen_final_gather_quality=1.5).items(): put(s, **{'override_' + k: True, k: x})
    put(v, settings=s); say('light')
def cameras():
    """the three pictures of the owner: [name, eye, looks at, field of view]"""
    l = []
    for i, (yaw, pit, dist, tx, ty, f) in enumerate(json.load(open(HERE + '/may.json'))['cam']):
        s = 3.2; d = (math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), -math.sin(pit)); t = (tx * s, ty * s, 0.); l.append(('nhin_%d' % (i + 1), P(*[t[j] - d[j] * dist * s for j in range(3)]), P(*t), math.degrees(2 * math.atan(.5 / f))))
    return l
def go(tell, *names):
    global say; say = tell
    for n in names: t = time.time(); globals()[n](); say('   %s %.1f s' % (n, time.time() - t))
    levels.save_current_level()
